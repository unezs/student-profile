import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.models import Skill, Specialty, Requirement, Prerequisite
import os
from dotenv import load_dotenv

load_dotenv()

TEST_DB_URL = os.getenv("DATABASE_TEST_URL")
if not TEST_DB_URL:
    raise RuntimeError("DATABASE_TEST_URL не задан в .env")

engine = create_engine(TEST_DB_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def seed_catalog(db):
    """Базовый каталог: навыки, специальность, требования, предпосылки."""
    # 1. Навыки
    db.add_all([
        Skill(id=1, name="Python"),
        Skill(id=2, name="ООП"),
        Skill(id=3, name="Django"),
        Skill(id=4, name="SQL"),
        Skill(id=5, name="PostgreSQL"),
        Skill(id=7, name="Python-test"),  # для test_profiles.py
    ])
    db.flush()

    # 2. Специальность
    db.add(Specialty(id=1, code="test", name="Тест"))
    db.flush()

    # 3. Требование только к Django (3), без Python и ООП
    db.add(Requirement(specialty_id=1, skill_id=3, required_level=2, priority=3))
    db.flush()

    # 4. Цепочка Python(1) → ООП(2) → Django(3)
    db.add_all([
        Prerequisite(source_skill_id=1, target_skill_id=2, type="prerequisite"),
        Prerequisite(source_skill_id=2, target_skill_id=3, type="prerequisite"),
    ])
    db.commit()
    return db