import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from dotenv import load_dotenv

load_dotenv()
base_dir = Path(__file__).resolve().parents[1]
engine = create_engine(os.getenv("DATABASE_URL") or f"sqlite:///{base_dir / 'profile.db'}")
SessionLocal = sessionmaker(autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    with SessionLocal() as db:
        yield db


def initialize():
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        for statement in (base_dir / "seed.sql").read_text(encoding="utf-8-sig").split(";"):
            if statement.strip():
                conn.exec_driver_sql(statement.strip() + " ON CONFLICT DO NOTHING")
        conn.exec_driver_sql("""UPDATE materials SET url='https://ubuntu.com/tutorials/command-line-for-beginners',
            title='Linux · Ubuntu', estimated_hours=NULL, checked_at='2026-12-30'
            WHERE url='https://linuxjourney.com/'""")
        conn.exec_driver_sql("""UPDATE materials SET url='https://docs.pytorch.org/tutorials/beginner/basics/intro.html',
            checked_at='2026-12-30' WHERE url='https://pytorch.org/tutorials/beginner/basics/intro.html'""")
        if engine.dialect.name == 'postgresql':
            for table in ("skills", "specialties", "materials"):
                conn.exec_driver_sql(
                    f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                    f"GREATEST(max(id), (SELECT last_value FROM {table}_id_seq))) FROM {table}"
                )
