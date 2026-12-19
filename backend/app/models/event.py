from datetime import datetime, timezone

from pydantic import Field

from backend.app.models.base import MongoDocument, PyObjectId


class EventDocument(MongoDocument):
    organizer_id: PyObjectId
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    event_date: datetime | None = None
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
