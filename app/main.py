from fastapi import FastAPI

from app.api.routes.applications import router as applications_router
from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.stats import router as stats_router
from app.api.routes.users import router as users_router

app = FastAPI(
    title="Cloud Job Tracker API",
    version="0.1.0",
    description="Backend API for tracking job applications and interview progress.",
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(applications_router)
app.include_router(stats_router)
