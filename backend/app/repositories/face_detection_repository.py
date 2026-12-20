
from bson import ObjectId
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.face_detection import FaceDetectionDocument


class FaceDetectionRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = (
            collection
            if collection is not None
            else get_database()["face_detections"]
        )

    def create(self, detection: FaceDetectionDocument) -> ObjectId:
        result = self.collection.insert_one(
            detection.model_dump(by_alias=True)
        )
        return result.inserted_id

    def find_by_id(self, detection_id: ObjectId) -> dict | None:
        return self.collection.find_one({"_id": detection_id})

    def list_by_image(self, image_id: ObjectId) -> list[dict]:
        return list(self.collection.find({"image_id": image_id}))

    def list_by_user(
        self,
        user_id: ObjectId,
        skip: int = 0,
        limit: int = 20,
    ) -> list[dict]:
        return list(
            self.collection.find({"user_id": user_id})
            .skip(skip)
            .limit(limit)
        )

    def delete_by_image(self, image_id: ObjectId) -> int:
        result = self.collection.delete_many({"image_id": image_id})
        return result.deleted_count

    def delete_by_image_except(
        self,
        image_id: ObjectId,
        keep_ids: list[ObjectId],
    ) -> int:
        result = self.collection.delete_many({
            "image_id": image_id,
            "_id": {"$nin": keep_ids},
        })
        return result.deleted_count

    def delete_by_id(self, detection_id: ObjectId) -> bool:
        result = self.collection.delete_one({"_id": detection_id})
        return result.deleted_count == 1

    def update_vector_reference(
        self,
        detection_id: ObjectId,
        vector_reference: str,
    ) -> bool:
        result = self.collection.update_one(
            {"_id": detection_id},
            {"$set": {"vector_reference": vector_reference}},
        )
        return result.matched_count == 1
