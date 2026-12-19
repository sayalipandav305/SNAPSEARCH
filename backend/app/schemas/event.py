
from datetime import datetime
from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    event_date: datetime | None = None


class EventResponse(BaseModel):
    id: str
    name: str
    description: str | None = None
    event_date: datetime | None = None
    created_at: datetime


class AlbumCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)


class AlbumResponse(BaseModel):
    id: str
    event_id: str
    name: str
    album_code: str
    status: str
    created_at: datetime
