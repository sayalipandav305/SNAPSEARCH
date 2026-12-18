from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app.core.config import settings
from backend.app.db.mongo import get_database
from backend.app.api.auth import router as auth_router
from backend.app.api.routes.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_database()["users"].create_index("email", unique=True)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Identity-aware multimodal photo retrieval platform.",
    lifespan=lifespan
)

app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@app.get("/")
def root():
    return {
        "message": "Welcome to SnapSearch AI 2.0",
        "version": settings.app_version,
        "docs": "/docs"
    }
