from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student, Specialty, StudentSkill, Route, RouteStep, RouteStepMaterial
from app.schemas import RouteRequest, RouteResponse, GapItem, StepItem, TransferredSkill
from app.services.gaps import (
    find_direct_gaps,
    expand_with_prerequisites,
    find_transferred_skills,
)
from app.services.route import build_route_order
from app.services.materials import find_materials_for_skill, estimate_hours
from app.services.errors import GraphCycleError

router = APIRouter(prefix="/api/v1/routes", tags=["routes"])


@router.post("", response_model=RouteResponse)
def create_route(payload: RouteRequest, db: Session = Depends(get_db)):
    # 1. проверить профиль и специальность
    student = db.query(Student).filter(Student.id == payload.profile_id).first()
    if not student:
        raise HTTPException(404, "Profile not found")
    specialty = db.query(Specialty).filter(
        Specialty.id == payload.specialty_id
    ).first()
    if not specialty:
        raise HTTPException(404, "Specialty not found")

    # 2. уровни студента
    student_levels = {
        s.skill_id: s.level
        for s in db.query(StudentSkill).filter(
            StudentSkill.student_id == payload.profile_id
        ).all()
    }

    # 3. прямые пробелы
    direct_gaps = find_direct_gaps(db, payload.profile_id, payload.specialty_id)

    # Check prerequisites even when the dependent skill itself is already known.
    roots = [dict(skill_id=r.skill_id) for r in specialty.requirements
             if r.required_level > 0 and student_levels.get(r.skill_id, 0) >= r.required_level]
    # 4. транзитивные предпосылки
    gaps_raw = expand_with_prerequisites(db, roots + direct_gaps, student_levels)[len(roots):]

    # 5. порядок маршрута (может бросить GraphCycleError)
    try:
        steps = build_route_order(db, gaps_raw)
    except GraphCycleError as e:
        raise HTTPException(
            status_code=409,
            detail={
                "error": {
                    "code": "GRAPH_CYCLE",
                    "message": "Cycle detected in prerequisite graph",
                    "details": {"cycle": e.cycle},
                }
            },
        )

    # 6. подбор материалов и оценка времени
    total_hours = 0.0
    for step in steps:
        mats = find_materials_for_skill(db, step["skill_id"])
        step["material_ids"] = [m.id for m in mats]
        total_hours += estimate_hours(mats)
    estimated_hours = total_hours

    # 7. что уже есть (transferred)
    transferred_raw = find_transferred_skills(
        db, payload.profile_id, payload.specialty_id
    )

    # 8. сохранить Route + RouteStep + RouteStepMaterial
    route = Route(
        student_id=payload.profile_id,
        specialty_id=payload.specialty_id,
        graph_version="v1",
        estimated_hours=estimated_hours,
    )
    db.add(route)
    db.flush()
    for step in steps:
        db.add(RouteStep(
            route_id=route.id,
            order=step["order"],
            skill_id=step["skill_id"],
        ))
        for mid in step["material_ids"]:
            db.add(RouteStepMaterial(
                route_id=route.id,
                order=step["order"],
                material_id=mid,
            ))
    db.commit()
    db.refresh(route)

    # 9. ответ
    return RouteResponse(
        id=route.id,
        graph_version=route.graph_version,
        gaps=[GapItem(
            skill_id=g["skill_id"],
            current_level=g["current_level"],
            required_level=g["required_level"],
            reason=g["reason"],
        ) for g in gaps_raw],
        steps=[StepItem(
            order=s["order"],
            skill_id=s["skill_id"],
            material_ids=s["material_ids"],
        ) for s in steps],
        transferred=[TransferredSkill(**t) for t in transferred_raw],
        estimated_hours=estimated_hours,
    )
