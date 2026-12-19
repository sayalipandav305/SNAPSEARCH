
import logging

from bson import ObjectId

from backend.app.models.image import ImageDocument
from backend.app.models.processing_job import ProcessingJobDocument
from backend.app.repositories.image_repository import ImageRepository
from backend.app.repositories.processing_job_repository import (
    ProcessingJobRepository,
)
from backend.app.services.album_service import AlbumService
from backend.app.services.exceptions import InvalidOperationError
from backend.app.services.storage_service import StorageService


logger = logging.getLogger(__name__)


class ImageService:

    def __init__(
        self,
        image_repository=None,
        album_service=None,
        storage_service=None,
        processing_job_repository=None,
    ):
        self.images = (
            image_repository
            if image_repository is not None
            else ImageRepository()
        )

        self.albums = (
            album_service
            if album_service is not None
            else AlbumService()
        )

        self.storage = (
            storage_service
            if storage_service is not None
            else StorageService()
        )

        self.processing_jobs = (
            processing_job_repository
            if processing_job_repository is not None
            else ProcessingJobRepository()
        )

    def store_uploaded_image(
        self,
        album_id: ObjectId,
        user_id: ObjectId,
        original_filename: str,
        file_bytes: bytes,
    ) -> ObjectId:

        # 1. Authorize before writing anything to disk.
        self.albums.ensure_access(album_id, user_id)

        # 2. Validate and securely store the actual image.
        stored = self.storage.save_image(
            data=file_bytes,
            album_id=str(album_id),
            original_filename=original_filename,
        )

        # 3. Create trusted metadata using backend-generated values.
        image = ImageDocument(
            album_id=album_id,
            uploader_id=user_id,
            storage_key=stored.storage_key,
            original_filename=stored.original_filename,
            content_type=stored.content_type,
            size_bytes=stored.size_bytes,
            metadata={
                "width": stored.width,
                "height": stored.height,
            },
        )

        # 4. Save image metadata.
        try:
            image_id = self.images.create(image)

        except Exception:
            self._cleanup_stored_file(stored.storage_key)
            raise

        # 5. Enqueue face detection after image metadata exists.
        job = ProcessingJobDocument(
            image_id=image_id,
            job_type="face_detection",
        )

        try:
            self.processing_jobs.create_job(job)

        except Exception:
            logger.exception(
                "Failed to enqueue face detection for image %s.",
                image_id,
            )

            # Compensate for a potentially ambiguous job insertion.
            self._cleanup_pending_job(image_id, "face_detection")

            # Remove image metadata.
            try:
                self.images.delete(image_id)
            except Exception:
                logger.exception(
                    "Failed to clean up image metadata for %s.",
                    image_id,
                )

            # Remove stored image file.
            self._cleanup_stored_file(stored.storage_key)

            raise

        return image_id

    def _cleanup_pending_job(
        self,
        image_id: ObjectId,
        job_type: str,
    ) -> None:
        try:
            self.processing_jobs.delete_by_image_and_type(
                image_id,
                job_type,
            )
        except Exception:
            logger.exception(
                "Failed to clean up pending processing job for image %s.",
                image_id,
            )

    def _cleanup_stored_file(self, storage_key: str) -> None:
        try:
            self.storage.delete(storage_key)
        except Exception:
            logger.exception(
                "Failed to clean up stored image file: %s.",
                storage_key,
            )

    def list_album_images(
        self,
        album_id: ObjectId,
        user_id: ObjectId,
        skip: int = 0,
        limit: int = 20,
    ) -> list[dict]:

        self.albums.ensure_access(album_id, user_id)

        return self.images.list_by_album(
            album_id,
            skip,
            limit,
        )
