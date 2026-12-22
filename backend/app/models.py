from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey,
    UniqueConstraint, CheckConstraint, Date, Float
)
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
from sqlalchemy import ForeignKeyConstraint

class Specialty(Base):
    __tablename__ = "specialties"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, nullable=False)

    requirements = relationship("Requirement", back_populates="specialty", cascade="all, delete-orphan")


class Skill(Base):
    __tablename__ = "skills"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String, nullable=True)


class Requirement(Base):
    __tablename__ = "requirements"
    specialty_id = Column(Integer, ForeignKey("specialties.id", ondelete="CASCADE"), primary_key=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
    required_level = Column(Integer, nullable=False)  # 0–3
    priority = Column(Integer, nullable=False)        # 1–3, 3 — высший

    specialty = relationship("Specialty", back_populates="requirements")
    skill = relationship("Skill")

    __table_args__ = (
        CheckConstraint("required_level >= 0 AND required_level <= 3", name="ck_requirement_level"),
        CheckConstraint("priority >= 1 AND priority <= 3", name="ck_requirement_priority"),
    )


class Prerequisite(Base):
    __tablename__ = "prerequisites"
    source_skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
    target_skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
    type = Column(String(50), nullable=False)  # например: 'prerequisite'

    __table_args__ = (
        CheckConstraint("source_skill_id <> target_skill_id", name="ck_prerequisite_no_self_loop"),
    )

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    skills = relationship("StudentSkill", back_populates="student", cascade="all, delete-orphan")
    routes = relationship("Route", back_populates="student", cascade="all, delete-orphan")


class StudentSkill(Base):
    __tablename__ = "student_skills"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    level = Column(Integer, nullable=False)  # 0–3

    student = relationship("Student", back_populates="skills")
    skill = relationship("Skill")

    __table_args__ = (
        UniqueConstraint("student_id", "skill_id", name="uq_student_skill"),
        CheckConstraint("level >= 0 AND level <= 3", name="ck_student_skill_level"),
    )
class Material(Base):
    __tablename__ = "materials"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    url = Column(String(500), nullable=False)
    type = Column(String(50), nullable=False)      # статья, видео, курс
    language = Column(String(10), nullable=False)  # ru, en
    estimated_hours = Column(Float, nullable=True)
    checked_at = Column(Date, nullable=False)

    skills = relationship("MaterialSkill", back_populates="material", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("estimated_hours IS NULL OR estimated_hours >= 0", name="ck_material_hours"),
    )


class MaterialSkill(Base):
    __tablename__ = "material_skills"
    material_id = Column(Integer, ForeignKey("materials.id", ondelete="CASCADE"), primary_key=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)

    material = relationship("Material", back_populates="skills")
    skill = relationship("Skill")


class Route(Base):
    __tablename__ = "routes"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    specialty_id = Column(Integer, ForeignKey("specialties.id", ondelete="CASCADE"), nullable=False)
    graph_version = Column(String(50), nullable=False)
    estimated_hours = Column(Float, nullable=True)

    student = relationship("Student", back_populates="routes")
    specialty = relationship("Specialty")
    steps = relationship("RouteStep", back_populates="route", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("estimated_hours IS NULL OR estimated_hours >= 0", name="ck_route_hours"),
    )


class RouteStep(Base):
    __tablename__ = "route_steps"
    route_id = Column(Integer, ForeignKey("routes.id", ondelete="CASCADE"), primary_key=True)
    order = Column(Integer, primary_key=True)  # начинается с 1
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)

    route = relationship("Route", back_populates="steps")
    skill = relationship("Skill")
    materials = relationship("RouteStepMaterial", back_populates="step", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("route_id", "skill_id", name="uq_route_step_skill"),
        CheckConstraint('"order" >= 1', name="ck_route_step_order"),
    )

class RouteStepMaterial(Base):
    __tablename__ = "route_step_materials"
    route_id = Column(Integer, primary_key=True)
    order = Column(Integer, primary_key=True)
    material_id = Column(Integer, ForeignKey("materials.id", ondelete="CASCADE"), primary_key=True)

    step = relationship("RouteStep", back_populates="materials")
    material = relationship("Material")

    __table_args__ = (
        ForeignKeyConstraint(
            ["route_id", "order"],
            ["route_steps.route_id", "route_steps.order"],
            ondelete="CASCADE",
            name="fk_route_step_materials_step"
        ),
    )