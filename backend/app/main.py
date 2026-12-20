
import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app.api.auth import router as auth_router
from backend.app.api.routes.events import router as events_router
from backend.app.api.routes.faces import router as faces_router
from backend.app.api.routes.health import router as health_router
from backend.app.api.routes.images import router as images_router
from backend.app.core.config import settings
from backend.app.db.indexes import initialize_indexes
from backend.app.workers.handlers.face_detection_handler import (
    FaceDetectionJobHandler,
)
from backend.app.workers.processing_worker import ProcessingWorker
from fastapi.middleware.cors import CORSMiddleware


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize MongoDB indexes before accepting requests.
    initialize_indexes()

    # Create the background processing worker.
    worker = ProcessingWorker()

    # Initialize the face detection handler.
    face_detection_handler = FaceDetectionJobHandler()

    # Share the worker's Qdrant client with API routes.
    app.state.qdrant_service = face_detection_handler.vector_service

    # Register image face-detection processing.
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
            # Close the shared Qdrant client during shutdown.
            face_detection_handler.vector_service.close()

            logger.info("SnapSearch AI background worker stopped.")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Identity-aware multimodal photo retrieval platform.",
    lifespan=lifespan,
)

# Allow the React frontend to communicate with FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health endpoints.
app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"],
)


# Authentication endpoints.
app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


# Image upload and retrieval endpoints.
app.include_router(
    images_router,
    prefix="/api/v1",
    tags=["Images"],
)


# Event and album endpoints.
app.include_router(
    events_router,
    prefix="/api/v1",
    tags=["Events & Albums"],
)


# Face registration and recognition endpoints.
app.include_router(
    faces_router,
    prefix="/api/v1",
    tags=["Face Recognition"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to SnapSearch AI 2.0",
        "version": settings.app_version,
        "docs": "/docs",
    }
