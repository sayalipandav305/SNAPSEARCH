
from bson import ObjectId

from backend.app.models.event import EventDocument
from backend.app.repositories.event_repository import EventRepository
from backend.app.services.exceptions import ResourceNotFoundError


class EventService:

    def __init__(self, event_repository=None):
        self.events = (
            event_repository
            if event_repository is not None
            else EventRepository()
        )

    def create_event(
        self,
        organizer_id: ObjectId,
        name: str,
        description: str | None = None,
        event_date=None,
    ) -> ObjectId:

        event = EventDocument(
            organizer_id=organizer_id,
            name=name,
            description=description,
            event_date=event_date,
        )

        return self.events.create(event)

    def get_event(
        self,
        event_id: ObjectId,
        user_id: ObjectId,
    ) -> dict:

        event = self.events.find_by_id(event_id)

        if not event or event.get("organizer_id") != user_id:
            raise ResourceNotFoundError("Event not found.")

        return event

    def list_my_events(
        self,
        organizer_id: ObjectId,
        skip: int = 0,
        limit: int = 20,
    ) -> list[dict]:

        return self.events.list_by_organizer(
            organizer_id,
            skip,
            limit,
        )
