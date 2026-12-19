from bson import ObjectId
from pymongo import DESCENDING
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.album import AlbumDocument


class AlbumRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = collection if collection is not None else get_database()["albums"]

    def create(self, album: AlbumDocument) -> ObjectId:
        result = self.collection.insert_one(
            album.model_dump(by_alias=True)
        )
        return result.inserted_id

    def find_by_id(self, album_id: ObjectId) -> dict | None:
        return self.collection.find_one({"_id": album_id})

    def find_by_code(self, album_code: str) -> dict | None:
        return self.collection.find_one({
            "album_code": album_code.strip().upper(),
            "status": "active"
        })

    def list_by_owner(
        self,
        owner_id: ObjectId,
        skip: int = 0,
        limit: int = 20
    ) -> list[dict]:
        return list(
            self.collection.find({"owner_id": owner_id})
            .sort("created_at", DESCENDING)
            .skip(skip)
            .limit(limit)
        )

    def update_status(
        self,
        album_id: ObjectId,
        status: str
    ) -> bool:
        result = self.collection.update_one(
            {"_id": album_id},
            {"$set": {"status": status}}
        )
        return result.modified_count > 0
