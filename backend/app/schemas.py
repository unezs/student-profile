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
    

class RouteRequest(BaseModel):
    profile_id: int
    specialty_id: int


class GapItem(BaseModel):
    skill_id: int
    current_level: int
    required_level: int
    reason: str  # "direct" | "prerequisite"


class StepItem(BaseModel):
    order: int
    skill_id: int
    material_ids: List[int] = []


class RouteResponse(BaseModel):
    id: int | None = None
    graph_version: str
    gaps: List[GapItem]
    steps: List[StepItem]
    estimated_hours: float | None = None