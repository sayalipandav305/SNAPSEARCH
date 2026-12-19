
import asyncio
import logging
from contextlib import asynccontextmanager
from backend.app.api.routes.images import router as images_router
from backend.app.api.routes.events import router as events_router
from fastapi import FastAPI

from backend.app.core.config import settings
from backend.app.db.indexes import initialize_indexes
from backend.app.api.auth import router as auth_router
from backend.app.api.routes.health import router as health_router

from backend.app.workers.processing_worker import ProcessingWorker
from backend.app.workers.handlers.face_detection_handler import (
    FaceDetectionJobHandler,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize MongoDB indexes before accepting requests.
    initialize_indexes()

    # Create the background processing worker.
    worker = ProcessingWorker()

    # Register image face-detection processing.
    face_detection_handler = FaceDetectionJobHandler()

    worker.register_handler(
        "face_detection",
        face_detection_handler,
    )

    # Keep worker accessible through application state.
    app.state.processing_worker = worker

    # Start background processing.
    worker_task = asyncio.create_task(
        worker.run(),
        name="snapsearch-processing-worker",
    )

    logger.info("SnapSearch AI background worker started.")

    try:
        yield

    finally:
        # Stop polling and allow the active job to finish.
        worker.stop()

        try:
            await worker_task
        except asyncio.CancelledError:
            logger.warning("Background worker task was cancelled.")
            raise
        finally:
            logger.info("SnapSearch AI background worker stopped.")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Identity-aware multimodal photo retrieval platform.",
    lifespan=lifespan,
)


app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"],
)

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"],
)

app.include_router(
    images_router,
    prefix="/api/v1",
    tags=["Images"],
)

@app.get("/")
def root():
    return {
        "message": "Welcome to SnapSearch AI 2.0",
        "version": settings.app_version,
        "docs": "/docs",
    }

app.include_router(
    events_router,
    prefix="/api/v1",
    tags=["Events & Albums"],
)