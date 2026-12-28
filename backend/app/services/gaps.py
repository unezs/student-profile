from app.models import Requirement, StudentSkill, Prerequisite


def find_direct_gaps(db, student_id: int, specialty_id: int) -> list[dict]:
    """Прямые пробелы: current_level < required_level."""
    reqs = db.query(Requirement).filter(
        Requirement.specialty_id == specialty_id
    ).all()
    student_levels = {
        s.skill_id: s.level
        for s in db.query(StudentSkill).filter(
            StudentSkill.student_id == student_id
        ).all()
    }
    gaps = []
    for req in reqs:
        current = student_levels.get(req.skill_id, 0)
        if current < req.required_level:
            gaps.append({
                "skill_id": req.skill_id,
                "current_level": current,
                "required_level": req.required_level,
                "priority": req.priority,       
                "reason": "direct",
            })
    return gaps


def expand_with_prerequisites(db, direct_gaps: list[dict],
                               student_levels: dict) -> list[dict]:
    """
    Транзитивные предпосылки: если пробел в C, а A => B => C,
    и A/B не освоены (level < 1), добавить их в пробелы.
    """
    gap_skill_ids = {g["skill_id"] for g in direct_gaps}
    result = list(direct_gaps)
    visited = set()

    def collect(skill_id: int):
        if skill_id in visited:
            return
        visited.add(skill_id)
        prereqs = db.query(Prerequisite).filter(
            Prerequisite.target_skill_id == skill_id
        ).all()
        for p in prereqs:
            src = p.source_skill_id
            if src not in gap_skill_ids:
                current = student_levels.get(src, 0)
                if current < 1:  # предпосылка не освоена
                    gap_skill_ids.add(src)
                    result.append({
                        "skill_id": src,
                        "current_level": current,
                        "required_level": 1,
                        "priority": 1,          # транзитивные — низший приоритет
                        "reason": "prerequisite",
                    })
                    collect(src)  # рекурсивно вверх

    for g in direct_gaps:
        collect(g["skill_id"])
    return result

def find_transferred_skills(db, student_id: int, specialty_id: int) -> list[dict]:
    """Навыки, которые уже освоены достаточно для специальности."""
    reqs = db.query(Requirement).filter(
        Requirement.specialty_id == specialty_id
    ).all()
    student_levels = {
        s.skill_id: s.level
        for s in db.query(StudentSkill).filter(
            StudentSkill.student_id == student_id
        ).all()
    }
    transferred = []
    for req in reqs:
        current = student_levels.get(req.skill_id, 0)
        if current >= req.required_level:
            transferred.append({
                "skill_id": req.skill_id,
                "current_level": current,
                "required_level": req.required_level,
            })
    return transferred