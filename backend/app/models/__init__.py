from backend.app.models.user import UserDocument
from backend.app.models.event import EventDocument
from backend.app.models.album import AlbumDocument
from backend.app.models.album_membership import AlbumMembershipDocument
from backend.app.models.image import ImageDocument
from backend.app.models.face_profile import FaceProfileDocument
from backend.app.models.face_detection import (
    BoundingBox,
    FaceDetectionDocument
)
from backend.app.models.image_embedding import ImageEmbeddingDocument
from backend.app.models.processing_job import ProcessingJobDocument

__all__ = [
    "UserDocument",
    "EventDocument",
    "AlbumDocument",
    "AlbumMembershipDocument",
    "ImageDocument",
    "FaceProfileDocument",
    "FaceDetectionDocument",
    "ImageEmbeddingDocument",
    "ProcessingJobDocument",
    "BoundingBox",
]
