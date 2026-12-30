from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.database import get_db
from app.models import Specialty, Student, Skill, Prerequisite
from app.services.route import build_route_order
from app.services.errors import GraphCycleError
from app.services.materials import find_materials_for_skill

router = APIRouter(prefix="/api/v1/plan")


class Plan(BaseModel):
    profile_id: int
    specialty_id: int
    focus: list[int] | None = Field(None, min_length=1, max_length=100)


@router.post("")
def plan(data: Plan, db=Depends(get_db)):
    student = db.get(Student, data.profile_id)
    role = db.get(Specialty, data.specialty_id)
    if not student or not role:
        raise HTTPException(404, "Профиль или специальность не найдены")
    current = {s.skill_id: s.level for s in student.skills}
    levels = {r.skill_id: r.required_level for r in role.requirements if r.required_level}
    priority = {r.skill_id: r.priority for r in role.requirements}
    if data.focus:
        if not set(data.focus) <= {s.id for s in db.query(Skill)}:
            raise HTTPException(422, "Неизвестный навык")
        levels = {i: levels.get(i, 1) for i in data.focus}
    direct = set(levels)
    parents = {}
    for edge in db.query(Prerequisite):
        parents.setdefault(edge.target_skill_id, []).append(edge.source_skill_id)
    queue = list(direct)
    while queue:
        for parent in parents.get(queue.pop(), []):
            if parent not in levels:
                levels[parent] = 1
                queue.append(parent)
    nodes = [dict(skill_id=i, priority=priority.get(i, 1)) for i in levels]
    try:
        ordered = build_route_order(db, nodes)
    except GraphCycleError:
        raise HTTPException(409, "Цикл в графе навыков")
    steps = []
    for step in ordered:
        i = step["skill_id"]
        if current.get(i, 0) < levels[i]:
            steps.append(dict(id=i, base=i not in direct, priority=priority.get(i, 1),
                              materials=[m.id for m in find_materials_for_skill(db, i)]))
    return dict(target=levels, steps=steps)
