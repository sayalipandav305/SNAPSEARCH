
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.api.deps import get_current_user
from backend.app.schemas.event import (
    EventCreate,
    EventResponse,
    AlbumCreate,
    AlbumResponse,
)
from backend.app.services.event_service import EventService
from backend.app.services.album_service import AlbumService
from backend.app.services.exceptions import (
    ResourceNotFoundError,
    PermissionDeniedError,
    ResourceConflictError,
)


router = APIRouter()


@router.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    data: EventCreate,
    current_user: dict = Depends(get_current_user),
):
    event_id = EventService().create_event(
        organizer_id=current_user["_id"],
        name=data.name,
        description=data.description,
        event_date=data.event_date,
    )

    event = EventService().get_event(
        event_id=event_id,
        user_id=current_user["_id"],
    )

    return EventResponse(
        id=str(event["_id"]),
        name=event["name"],
        description=event.get("description"),
        event_date=event.get("event_date"),
        created_at=event["created_at"],
    )


@router.get(
    "/events",
    response_model=list[EventResponse],
)
def list_my_events(
    current_user: dict = Depends(get_current_user),
):
    events = EventService().list_my_events(
        organizer_id=current_user["_id"],
    )

    return [
        EventResponse(
            id=str(event["_id"]),
            name=event["name"],
            description=event.get("description"),
            event_date=event.get("event_date"),
            created_at=event["created_at"],
        )
        for event in events
    ]


@router.post(
    "/events/{event_id}/albums",
    response_model=AlbumResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_album(
    event_id: str,
    data: AlbumCreate,
    current_user: dict = Depends(get_current_user),
):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid event ID.",
        )

    try:
        album_id = AlbumService().create_album(
            owner_id=current_user["_id"],
            event_id=ObjectId(event_id),
            name=data.name,
        )

        album = AlbumService().get_album(album_id)

    except ResourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except PermissionDeniedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except ResourceConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return AlbumResponse(
        id=str(album["_id"]),
        event_id=str(album["event_id"]),
        name=album["name"],
        album_code=album["album_code"],
        status=album["status"],
        created_at=album["created_at"],
    )
