from datetime import datetime, timezone

from pydantic import Field

from backend.app.models.base import MongoDocument, PyObjectId


class ImageEmbeddingDocument(MongoDocument):
    image_id: PyObjectId
    model_name: str
    model_version: str
    vector_reference: str
    description: str | None = None
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
