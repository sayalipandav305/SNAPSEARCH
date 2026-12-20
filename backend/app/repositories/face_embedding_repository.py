
from bson import ObjectId
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.face_embedding import FaceEmbeddingDocument


class FaceEmbeddingRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = (
            collection
            if collection is not None
            else get_database()["face_embeddings"]
        )

    def create(self, embedding: FaceEmbeddingDocument) -> ObjectId:
        result = self.collection.insert_one(
            embedding.model_dump(by_alias=True)
        )
        return result.inserted_id

    def list_by_image(self, image_id: ObjectId) -> list[dict]:
        return list(self.collection.find({"image_id": image_id}))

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

    def delete_by_id(self, embedding_id: ObjectId) -> bool:
        result = self.collection.delete_one({"_id": embedding_id})
        return result.deleted_count == 1
