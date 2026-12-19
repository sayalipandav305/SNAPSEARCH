from datetime import datetime, timezone
from typing import Literal

from pydantic import Field

from backend.app.models.base import MongoDocument, PyObjectId


class AlbumMembershipDocument(MongoDocument):
    album_id: PyObjectId
    user_id: PyObjectId
    role: Literal["owner", "member"] = "member"
    joined_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
