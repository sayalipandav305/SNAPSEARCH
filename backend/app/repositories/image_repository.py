from bson import ObjectId
from pymongo import DESCENDING
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.image import ImageDocument
from datetime import datetime, timezone


class ImageRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = collection if collection is not None else get_database()["images"]

    def create(self, image: ImageDocument) -> ObjectId:
        result = self.collection.insert_one(
            image.model_dump(by_alias=True)
        )
        return result.inserted_id

    def find_by_id(self, image_id: ObjectId) -> dict | None:
        return self.collection.find_one({"_id": image_id})

    def list_by_album(
        self,
        album_id: ObjectId,
        skip: int = 0,
        limit: int = 20
    ) -> list[dict]:
        return list(
            self.collection.find({"album_id": album_id})
            .sort("created_at", DESCENDING)
            .skip(skip)
            .limit(limit)
        )

    def update_processing_status(
        self,
        image_id: ObjectId,
        processing_status: str,
    ) -> bool:
        result = self.collection.update_one(
            {"_id": image_id},
            {
                "$set": {
                    "processing_status": processing_status,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )
        return result.matched_count == 1
    def count_by_album(self, album_id: ObjectId) -> int:
        return self.collection.count_documents({
            "album_id": album_id
        })
    
    def delete(self, image_id: ObjectId) -> bool:
        result = self.collection.delete_one({"_id": image_id})
        return result.deleted_count == 1