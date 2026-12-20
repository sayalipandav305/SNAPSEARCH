from datetime import datetime, timezone

from pydantic import Field

from backend.app.models.base import MongoDocument, PyObjectId


class FaceEmbeddingDocument(MongoDocument):
    image_id: PyObjectId
    face_detection_id: PyObjectId
    vector_id: str

    model_name: str
    model_version: str

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )