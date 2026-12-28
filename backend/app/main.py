from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import profiles, specialties, routes, materials

app = FastAPI(title="Skill Graph API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(profiles.router)
app.include_router(specialties.router)
app.include_router(routes.router)
app.include_router(materials.router)

@app.get("/")
def root(): return {"status": "ok"}
