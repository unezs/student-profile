from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Material, MaterialSkill
from app.schemas import MaterialItem, MaterialListResponse
from app.services.materials import get_material_skill_ids

router = APIRouter(prefix="/api/v1/materials", tags=["materials"])


@router.get("", response_model=MaterialListResponse)
def list_materials(
    skill_id: int = Query(..., description="ID навыка"),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Material)
        .join(MaterialSkill, MaterialSkill.material_id == Material.id)
        .filter(MaterialSkill.skill_id == skill_id)
        .all()
    )
    items = []
    for m in rows:
        items.append(MaterialItem(
            id=m.id,
            title=m.title,
            url=m.url,
            type=m.type,
            language=m.language,
            skill_ids=get_material_skill_ids(db, m.id),
            estimated_hours=m.estimated_hours,
            checked_at=m.checked_at,
        ))
    return MaterialListResponse(items=items)