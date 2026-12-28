from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student, Specialty, StudentSkill, Route, RouteStep
from app.schemas import RouteRequest, RouteResponse, GapItem, StepItem
from app.services.gaps import find_direct_gaps, expand_with_prerequisites
from app.services.route import build_route_order
from app.services.errors import GraphCycleError

router = APIRouter(prefix="/api/v1/routes", tags=["routes"])


@router.post("", response_model=RouteResponse)
def create_route(payload: RouteRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == payload.profile_id).first()
    if not student:
        raise HTTPException(404, "Profile not found")
    specialty = db.query(Specialty).filter(Specialty.id == payload.specialty_id).first()
    if not specialty:
        raise HTTPException(404, "Specialty not found")

    student_levels = {
        s.skill_id: s.level
        for s in db.query(StudentSkill).filter(
            StudentSkill.student_id == payload.profile_id
        ).all()
    }

    # 1. прямые пробелы (список словарей)
    direct_gaps = find_direct_gaps(db, payload.profile_id, payload.specialty_id)

    # 2. транзитивные предпосылки (список словарей)
    gaps_raw = expand_with_prerequisites(db, direct_gaps, student_levels)

    # 3. порядок маршрута — передаём СЛОВАРИ, не GapItem
    try:
        steps = build_route_order(db, gaps_raw)
    except GraphCycleError as e:
        raise HTTPException(409, detail={
            "error": {
                "code": "GRAPH_CYCLE",
                "message": "Cycle detected in prerequisite graph",
                "details": {"cycle": e.cycle},
            }
        })

    # 4. сохранить Route + RouteStep
    route = Route(
        student_id=payload.profile_id,
        specialty_id=payload.specialty_id,
        graph_version="v1",
        estimated_hours=0.0,
    )
    db.add(route)
    db.flush()
    for step in steps:
        db.add(RouteStep(
            route_id=route.id,
            order=step["order"],
            skill_id=step["skill_id"],
        ))
    db.commit()
    db.refresh(route)

    # 5. ответ — здесь уже GapItem
    return RouteResponse(
        id=route.id,
        graph_version=route.graph_version,
        gaps=[GapItem(
            skill_id=g["skill_id"],
            current_level=g["current_level"],
            required_level=g["required_level"],
            reason=g["reason"],
        ) for g in gaps_raw],
        steps=[StepItem(**s) for s in steps],
        estimated_hours=0.0,
    )