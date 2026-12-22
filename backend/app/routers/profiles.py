from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student, StudentSkill, Skill, Specialty
from app.schemas import ProfileCreate, ProfileUpdate, ProfileResponse, SkillItem, SpecialtyResponse, SpecialtyListResponse

router = APIRouter(prefix="/api/v1/profiles", tags=["profiles"])

def _resp(s: Student) -> ProfileResponse:
    return ProfileResponse(
        id=s.id,
        skills=[SkillItem(skill_id=x.skill_id, level=x.level) for x in s.skills],
        created_at=s.created_at,
    )

def _check_skills(db: Session, items):
    for it in items:
        if not db.query(Skill).filter(Skill.id == it.skill_id).first():
            raise HTTPException(404, f"Skill {it.skill_id} not found")

@router.post("", response_model=ProfileResponse, status_code=201)
def create_profile(payload: ProfileCreate, db: Session = Depends(get_db)):
    _check_skills(db, payload.skills)
    student = Student()
    db.add(student); db.flush()
    for it in payload.skills:
        db.add(StudentSkill(student_id=student.id, skill_id=it.skill_id, level=it.level))
    db.commit(); db.refresh(student)
    return _resp(student)

@router.get("/{profile_id}", response_model=ProfileResponse)
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    s = db.query(Student).filter(Student.id == profile_id).first()
    if not s: raise HTTPException(404, "Profile not found")
    return _resp(s)

@router.put("/{profile_id}", response_model=ProfileResponse)
def update_profile(profile_id: int, payload: ProfileUpdate, db: Session = Depends(get_db)):
    s = db.query(Student).filter(Student.id == profile_id).first()
    if not s: raise HTTPException(404, "Profile not found")
    _check_skills(db, payload.skills)
    db.query(StudentSkill).filter(StudentSkill.student_id == profile_id).delete()
    for it in payload.skills:
        db.add(StudentSkill(student_id=profile_id, skill_id=it.skill_id, level=it.level))
    db.commit(); db.refresh(s)
    return _resp(s)

@router.get("", response_model=SpecialtyListResponse)
def list_specialties(db: Session = Depends(get_db)):
    items = db.query(Specialty).all()
    return SpecialtyListResponse(
        specialties=[SpecialtyResponse.model_validate(s) for s in items]
    )