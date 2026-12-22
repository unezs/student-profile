from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

class SkillItem(BaseModel):
    skill_id: int
    level: int = Field(..., ge=0, le=3)  # уровень 4 -> 422

class ProfileCreate(BaseModel):
    skills: List[SkillItem] = []

class ProfileUpdate(BaseModel):
    skills: List[SkillItem] = []

class ProfileResponse(BaseModel):
    id: int
    skills: List[SkillItem]
    created_at: datetime | None = None
    class Config:
        from_attributes = True

class SpecialtyResponse(BaseModel):
    id: int
    code: str
    name: str

    class Config:
        from_attributes = True

class SpecialtyListResponse(BaseModel):
    specialties: List[SpecialtyResponse]