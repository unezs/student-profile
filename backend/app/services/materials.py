from app.models import Material, MaterialSkill


def find_materials_for_skill(db, skill_id: int, limit: int = 3) -> list[Material]:
    """Найти материалы для навыка (до limit штук)."""
    return (
        db.query(Material)
        .join(MaterialSkill, MaterialSkill.material_id == Material.id)
        .filter(MaterialSkill.skill_id == skill_id)
        .order_by(Material.id)
        .limit(limit)
        .all()
    )


def estimate_hours(materials: list[Material]) -> float:
    """Суммарное время по материалам (null игнорируется)."""
    total = 0.0
    for m in materials:
        if m.estimated_hours is not None:
            total += m.estimated_hours
    return total


def get_material_skill_ids(db, material_id: int) -> list[int]:
    """Все skill_id, к которым привязан материал."""
    rows = db.query(MaterialSkill).filter(
        MaterialSkill.material_id == material_id
    ).all()
    return [r.skill_id for r in rows]