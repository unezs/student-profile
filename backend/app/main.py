from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from app.database import initialize, get_db
from app.routers import profiles, specialties, routes, materials, jobs, plan
from app.models import Skill, Specialty, Prerequisite, MaterialSkill


@asynccontextmanager
async def lifespan(app):
    if get_db not in app.dependency_overrides:
        initialize()
    yield


app = FastAPI(title="Skill Graph API", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
for module in (profiles, specialties, routes, materials, jobs, plan):
    app.include_router(module.router)


@app.get("/api/v1/catalog")
def catalog(db=Depends(get_db)):
    return {
        "skills": {x.id: x.name for x in db.query(Skill)},
        "roles": [dict(id=x.id, name=x.name, code=x.code,
                       needs={r.skill_id: r.required_level for r in x.requirements if r.required_level})
                  for x in db.query(Specialty).order_by(Specialty.id)],
        "edges": [[p.source_skill_id, p.target_skill_id] for p in db.query(Prerequisite)],
        "materials": {m.material_id: dict(title=m.material.title, url=m.material.url,
                                          hours=m.material.estimated_hours, lang=m.material.language)
                      for m in db.query(MaterialSkill)}
    }


dist = Path(__file__).resolve().parents[2] / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True), name="ui")
