from pydantic import BaseModel, Field, ConfigDict
from typing import List
from datetime import datetime, date

# ============ Профиль ============

class SkillItem(BaseModel):
    skill_id: int
    level: int = Field(..., ge=0, le=3, strict=True)


class ProfileCreate(BaseModel):
    skills: List[SkillItem] = []


class ProfileUpdate(BaseModel):
    skills: List[SkillItem] = []


class ProfileResponse(BaseModel):
    id: int
    skills: List[SkillItem]
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# ============ Специальности (K1) ============

class SpecialtyResponse(BaseModel):
    id: int
    code: str
    name: str

    model_config = ConfigDict(from_attributes=True)


class SpecialtyListResponse(BaseModel):
    specialties: List[SpecialtyResponse]


# ============ Материалы (K3) ============

class MaterialItem(BaseModel):
    id: int
    title: str
    url: str
    type: str
    language: str
    skill_ids: List[int] = []
    estimated_hours: float | None = None
    checked_at: date

    model_config = ConfigDict(from_attributes=True)


class MaterialListResponse(BaseModel):
    items: List[MaterialItem]


# ============ Маршрут (K2) ============

class RouteRequest(BaseModel):
    profile_id: int
    specialty_id: int


class GapItem(BaseModel):
    skill_id: int
    current_level: int
    required_level: int
    reason: str


class StepItem(BaseModel):
    order: int
    skill_id: int
    material_ids: List[int] = []


class TransferredSkill(BaseModel):
    skill_id: int
    current_level: int
    required_level: int


class RouteResponse(BaseModel):
    id: int | None = None
    graph_version: str
    gaps: List[GapItem]
    steps: List[StepItem]
    transferred: List[TransferredSkill] = []
    estimated_hours: float | None = None
