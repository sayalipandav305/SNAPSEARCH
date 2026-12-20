
import asyncio
from typing import Any
from uuid import uuid4

from bson import ObjectId

from backend.app.models.face_detection import (
    BoundingBox,
    FaceDetectionDocument,
)
from backend.app.models.face_embedding import FaceEmbeddingDocument
from backend.app.repositories.image_repository import ImageRepository
from backend.app.repositories.face_detection_repository import (
    FaceDetectionRepository,
)
from backend.app.repositories.face_embedding_repository import (
    FaceEmbeddingRepository,
)
from backend.app.services.storage_service import StorageService
from backend.app.services.face_detection_service import FaceDetectionService
from backend.app.services.face_embedding_service import FaceEmbeddingService
from backend.app.services.vector.qdrant_service import QdrantService


class FaceDetectionJobHandler:
    def __init__(
        self,
        image_repository=None,
        detection_repository=None,
        storage_service=None,
        detection_service=None,
        embedding_repository=None,
        embedding_service=None,
        vector_service=None,
    ):
        self.image_repository = image_repository or ImageRepository()
        self.detection_repository = (
            detection_repository or FaceDetectionRepository()
        )
        self.embedding_repository = (
            embedding_repository or FaceEmbeddingRepository()
        )
        self.storage_service = storage_service or StorageService()
        self.detection_service = detection_service or FaceDetectionService()
        self.embedding_service = (
            embedding_service or FaceEmbeddingService()
        )
        self.vector_service = vector_service or QdrantService()

    async def __call__(self, job: dict[str, Any]) -> None:
        image_id = job.get("image_id")

        if isinstance(image_id, str):
            if not ObjectId.is_valid(image_id):
                raise ValueError("Invalid image ID.")
            image_id = ObjectId(image_id)

        if not isinstance(image_id, ObjectId):
            raise ValueError("Invalid image ID.")

        image = self.image_repository.find_by_id(image_id)

        if image is None:
            raise ValueError(f"Image not found: {image_id}")

        if not self.image_repository.update_processing_status(
            image_id, "processing"
        ):
            raise RuntimeError("Could not update image status.")

        image_path = self.storage_service.get_path(image["storage_key"])

        detections = await asyncio.to_thread(
            self.detection_service.detect_faces,
            image_path,
        )

        # Stage new detections and embeddings before replacing old data.
        staged_detections = []
        staged_vectors = []
        staged_embedding_ids = []

        try:
            for result in detections:
                detection = FaceDetectionDocument(
                    image_id=image_id,
                    bounding_box=BoundingBox(**result["bounding_box"]),
                    confidence_score=result.get(
                        "confidence_score",
                        result.get("confidence"),
                    ),
                    model_name=result["model_name"],
                    model_version=result["model_version"],
                )

                detection_id = self.detection_repository.create(detection)

                staged_detections.append(detection_id)

                vector_id = str(uuid4())

                embedding = await asyncio.to_thread(
                    self.embedding_service.generate_embedding,
                    image_path,
                    result["bounding_box"],
                )

                await asyncio.to_thread(
                    self.vector_service.upsert_face_vector,
                    vector_id,
                    embedding,
                    {
                        "image_id": str(image_id),
                        "face_detection_id": str(detection_id),
                        "album_id": str(image["album_id"]),
                        "model_name": self.embedding_service.MODEL_NAME,
                    },
                )

                staged_vectors.append(vector_id)

                embedding_document = FaceEmbeddingDocument(
                    image_id=image_id,
                    face_detection_id=detection_id,
                    vector_id=vector_id,
                    model_name=self.embedding_service.MODEL_NAME,
                    model_version=self.embedding_service.MODEL_VERSION,
                )

                embedding_id = self.embedding_repository.create(
                    embedding_document
                )

                staged_embedding_ids.append(embedding_id)

                self.detection_repository.update_vector_reference(
                    detection_id,
                    vector_id,
                )

            # New data is ready. Now replace the previous version.
            previous_embeddings = self.embedding_repository.list_by_image(
                image_id
            )

            staged_vector_set = set(staged_vectors)

            for previous in previous_embeddings:
                if previous["vector_id"] not in staged_vector_set:
                    self.vector_service.delete_face_vector(
                        previous["vector_id"]
                    )

            self.embedding_repository.delete_by_image_except(
                image_id,
                staged_embedding_ids,
            )

            self.detection_repository.delete_by_image_except(
                image_id,
                staged_detections,
            )

        except Exception:
            # Remove only data created by this processing attempt.
            for vector_id in staged_vectors:
                try:
                    self.vector_service.delete_face_vector(vector_id)
                except Exception:
                    pass

            for embedding_id in staged_embedding_ids:
                try:
                    self.embedding_repository.delete_by_id(embedding_id)
                except Exception:
                    pass

            for detection_id in staged_detections:
                try:
                    self.detection_repository.delete_by_id(detection_id)
                except Exception:
                    pass

            raise

        if not self.image_repository.update_processing_status(
            image_id, "completed"
        ):
            raise RuntimeError("Could not mark image as completed.")
