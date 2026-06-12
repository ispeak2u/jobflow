from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.routers import applications, automation, dashboard, jobs, profile, search

app = FastAPI(title="TalentFlow API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


app.mount("/resumes", StaticFiles(directory=str(settings.resumes_dir)), name="resumes")
app.mount("/screenshots", StaticFiles(directory=str(settings.screenshots_dir)), name="screenshots")

app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(profile.router)
app.include_router(search.router)
app.include_router(dashboard.router)
app.include_router(automation.router)


@app.get("/health")
def health():
    return {"status": "ok"}
