from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import Field

from backend.app.models.base import MongoDocument, PyObjectId


class ImageDocument(MongoDocument):
    album_id: PyObjectId
    uploader_id: PyObjectId
    storage_key: str
    original_filename: str
    content_type: str
    size_bytes: int = Field(gt=0)
    metadata: dict[str, Any] = Field(default_factory=dict)
    processing_status: Literal[
        "pending", "processing", "completed", "failed"
    ] = "pending"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
