from fastapi import FastAPI

from app.api.routes.health import router as health_router

app = FastAPI(
    title="Cloud Job Tracker API",
    version="0.1.0",
    description="Backend API for tracking job applications and interview progress.",
)

app.include_router(health_router)
