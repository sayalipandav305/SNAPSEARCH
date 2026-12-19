from datetime import datetime, timezone
from typing import Literal

from pydantic import Field

from backend.app.models.base import MongoDocument, PyObjectId


ProcessingJobStatus = Literal[
    "pending",
    "processing",
    "completed",
    "failed",
]


class ProcessingJobDocument(MongoDocument):
    image_id: PyObjectId
    job_type: str = Field(min_length=1, max_length=100)

    status: ProcessingJobStatus = "pending"

    attempts: int = Field(default=0, ge=0)
    max_attempts: int = Field(default=3, gt=0)

    priority: int = Field(default=0)

    available_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    locked_by: str | None = None
    lease_token: str | None = None
    lease_expires_at: datetime | None = None

    last_error: str | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
