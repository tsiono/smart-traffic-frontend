from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes.health import router as health_router
from app.api.v1.routes.auth import router as auth_router
from app.api.v1.routes.users import router as users_router
from app.api.v1.routes.intersections import router as intersections_router
from app.api.v1.routes.devices import router as devices_router
from app.api.v1.routes.traffic import router as traffic_router
from app.api.v1.routes.alerts import router as alerts_router
from app.api.v1.routes.ingestion import router as ingestion_router
from app.api.v1.routes.ai_models import router as ai_models_router
from app.api.v1.routes.predictions import router as predictions_router
from app.api.v1.routes.rl_control import router as rl_control_router
from app.api.v1.routes.cv_processing import router as cv_processing_router
from app.core.config import settings

app = FastAPI(
    title="Smart Traffic Management System API",
    version="0.1.0",
    description="Backend API for Smart Traffic Management System - Sprint 4",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api/v1/health", tags=["health"])
app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users_router, prefix="/api/v1/users", tags=["users"])
app.include_router(intersections_router, prefix="/api/v1/intersections", tags=["intersections"])
app.include_router(devices_router, prefix="/api/v1", tags=["devices"])
app.include_router(traffic_router, prefix="/api/v1/traffic", tags=["traffic"])
app.include_router(alerts_router, prefix="/api/v1/alerts", tags=["alerts"])
app.include_router(ingestion_router, prefix="/api/v1/ingestion", tags=["ingestion"])
app.include_router(ai_models_router, prefix="/api/v1/ai/models", tags=["ai-models"])
app.include_router(predictions_router, prefix="/api/v1/ai/predictions", tags=["predictions"])
app.include_router(rl_control_router, prefix="/api/v1/ai/rl", tags=["rl-control"])
app.include_router(cv_processing_router, prefix="/api/v1/ai/cv", tags=["cv-processing"])


@app.get("/api/v1", tags=["root"])
def read_root():
    return {"message": "Smart Traffic Management System API - Sprint 4"}
