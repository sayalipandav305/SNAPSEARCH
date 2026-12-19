from datetime import datetime, timezone

from bson import ObjectId
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.face_profile import FaceProfileDocument


class FaceProfileRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = (
            collection
            if collection is not None
            else get_database()["face_profiles"]
        )

    def create(self, profile: FaceProfileDocument) -> ObjectId:
        result = self.collection.insert_one(
            profile.model_dump(by_alias=True)
        )
        return result.inserted_id

    def find_by_id(self, profile_id: ObjectId) -> dict | None:
        return self.collection.find_one({"_id": profile_id})

    def find_by_user_and_model(
        self,
        user_id: ObjectId,
        model_name: str,
        model_version: str,
    ) -> dict | None:
        return self.collection.find_one({
            "user_id": user_id,
            "model_name": model_name,
            "model_version": model_version,
        })

    def list_by_user(self, user_id: ObjectId) -> list[dict]:
        return list(
            self.collection.find({"user_id": user_id})
        )

    def update_vector_reference(
        self,
        profile_id: ObjectId,
        vector_reference: str,
        quality_score: float | None = None,
    ) -> bool:
        updates = {
            "vector_reference": vector_reference,
            "updated_at": datetime.now(timezone.utc),
        }

        if quality_score is not None:
            updates["quality_score"] = quality_score

        result = self.collection.update_one(
            {"_id": profile_id},
            {"$set": updates},
        )
        return result.modified_count > 0

    def delete(self, profile_id: ObjectId) -> bool:
        result = self.collection.delete_one(
            {"_id": profile_id}
        )
        return result.deleted_count == 1
