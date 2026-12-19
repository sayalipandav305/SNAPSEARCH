from bson import ObjectId
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.user import UserDocument


class UserRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = (
            collection
            if collection is not None
            else get_database()["users"]
        )

    def create(self, user: UserDocument) -> ObjectId:
        document = user.model_dump(by_alias=True)
        result = self.collection.insert_one(document)
        return result.inserted_id

    def find_by_email(self, email: str) -> dict | None:
        return self.collection.find_one({
            "email": email.strip().lower()
        })

    def find_active_by_id(self, user_id: ObjectId) -> dict | None:
        return self.collection.find_one({
            "_id": user_id,
            "is_active": True
        })
