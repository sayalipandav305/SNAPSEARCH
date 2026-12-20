
from datetime import datetime, timezone

from pydantic import Field, field_validator

from backend.app.models.base import MongoDocument


class UserDocument(MongoDocument):
    email: str = Field(min_length=5, max_length=254)
    password_hash: str | None = None
    google_id: str | None = None

    is_active: bool = True
    role: str = "user"

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()
