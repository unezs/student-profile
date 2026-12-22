from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Specialty
from app.schemas import SpecialtyResponse, SpecialtyListResponse

router = APIRouter(prefix="/api/v1/specialties", tags=["specialties"])


@router.get("", response_model=SpecialtyListResponse)
def list_specialties(db: Session = Depends(get_db)):
    items = db.query(Specialty).all()
    return SpecialtyListResponse(
        specialties=[SpecialtyResponse.model_validate(s) for s in items]
    )