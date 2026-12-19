from datetime import datetime, timezone

from pydantic import BaseModel, Field

from backend.app.models.base import MongoDocument, PyObjectId


class BoundingBox(BaseModel):
    x: float = Field(ge=0)
    y: float = Field(ge=0)
    width: float = Field(gt=0)
    height: float = Field(gt=0)


class FaceDetectionDocument(MongoDocument):
    image_id: PyObjectId
    user_id: PyObjectId | None = None
    bounding_box: BoundingBox
    confidence_score: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )
    model_name: str
    model_version: str
    vector_reference: str | None = None
    similarity_score: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )