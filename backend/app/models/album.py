from datetime import datetime, timezone
from typing import Literal

from pydantic import Field, field_validator

from backend.app.models.base import MongoDocument, PyObjectId


class AlbumDocument(MongoDocument):
    event_id: PyObjectId
    owner_id: PyObjectId
    album_code: str = Field(min_length=4, max_length=20)
    name: str = Field(min_length=2, max_length=150)
    status: Literal["active", "archived"] = "active"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("album_code")
    @classmethod
    def normalize_album_code(cls, value: str) -> str:
        return value.strip().upper()
