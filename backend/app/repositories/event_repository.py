from bson import ObjectId
from pymongo import DESCENDING
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.event import EventDocument


class EventRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = collection if collection is not None else get_database()["events"]

    def create(self, event: EventDocument) -> ObjectId:
        result = self.collection.insert_one(
            event.model_dump(by_alias=True)
        )
        return result.inserted_id

    def find_by_id(self, event_id: ObjectId) -> dict | None:
        return self.collection.find_one({"_id": event_id})

    def list_by_organizer(
        self,
        organizer_id: ObjectId,
        skip: int = 0,
        limit: int = 20
    ) -> list[dict]:
        return list(
            self.collection.find({"organizer_id": organizer_id})
            .sort("created_at", DESCENDING)
            .skip(skip)
            .limit(limit)
        )
