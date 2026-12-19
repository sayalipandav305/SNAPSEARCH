from datetime import datetime, timezone

from pydantic import Field

from backend.app.models.base import MongoDocument, PyObjectId


class FaceProfileDocument(MongoDocument):
    user_id: PyObjectId
    model_name: str
    model_version: str
    vector_reference: str
    quality_score: float | None = Field(default=None, ge=0, le=1)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
