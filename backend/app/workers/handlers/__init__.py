
import asyncio
from typing import Any

from bson import ObjectId

from backend.app.models.face_detection import (
    BoundingBox,
    FaceDetectionDocument,
)
from backend.app.repositories.image_repository import ImageRepository
from backend.app.repositories.face_detection_repository import (
    FaceDetectionRepository,
)
from backend.app.services.storage_service import StorageService
from backend.app.services.face_detection_service import FaceDetectionService


class FaceDetectionJobHandler:
    def __init__(
        self,
        image_repository: ImageRepository | None = None,
        detection_repository: FaceDetectionRepository | None = None,
        storage_service: StorageService | None = None,
        detection_service: FaceDetectionService | None = None,
    ):
        self.image_repository = image_repository or ImageRepository()
        self.detection_repository = (
            detection_repository or FaceDetectionRepository()
        )
        self.storage_service = storage_service or StorageService()
        self.detection_service = detection_service or FaceDetectionService()

    async def __call__(self, job: dict[str, Any]) -> None:
        image_id = job.get("image_id")

        if isinstance(image_id, str):
            if not ObjectId.is_valid(image_id):
                raise ValueError("Invalid image ID.")
            image_id = ObjectId(image_id)

        if not isinstance(image_id, ObjectId):
            raise ValueError("Processing job has an invalid image ID.")

        image = self.image_repository.find_by_id(image_id)

        if image is None:
            raise ValueError(f"Image not found: {image_id}")

        if not self.image_repository.update_processing_status(
            image_id, "processing"
        ):
            raise RuntimeError("Could not update image processing status.")

        image_path = self.storage_service.get_path(image["storage_key"])

        # RetinaFace is synchronous and CPU-intensive.
        # Run it in a separate thread so the worker heartbeat can continue.
        detections = await asyncio.to_thread(
            self.detection_service.detect_faces,
            image_path,
        )

        # Clear previous results so retries don't create duplicate detections.
        self.detection_repository.delete_by_image(image_id)

        for result in detections:
            detection = FaceDetectionDocument(
                image_id=image_id,
                user_id=image.get("uploader_id"),
                bounding_box=BoundingBox(
                    **result["bounding_box"]
                ),
                confidence_score=result.get(
                    "confidence_score",
                    result.get("confidence"),
                ),
                model_name=result["model_name"],
                model_version=result["model_version"],
            )

            self.detection_repository.create(detection)

        if not self.image_repository.update_processing_status(
            image_id, "completed"
        ):
            raise RuntimeError("Could not mark image as completed.")
