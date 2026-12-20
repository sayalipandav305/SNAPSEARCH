from bson import ObjectId
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.album_membership import AlbumMembershipDocument


class AlbumMembershipRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = (
            collection
            if collection is not None
            else get_database()["album_members"]
        )

    def add_member(
        self,
        membership: AlbumMembershipDocument
    ) -> ObjectId:
        result = self.collection.insert_one(
            membership.model_dump(by_alias=True)
        )
        return result.inserted_id

    def find_membership(
        self,
        album_id: ObjectId,
        user_id: ObjectId
    ) -> dict | None:
        return self.collection.find_one({
            "album_id": album_id,
            "user_id": user_id
        })


    def list_album_ids_by_user(self, user_id: ObjectId) -> list[ObjectId]:
        memberships = self.collection.find(
            {"user_id": user_id},
            {"album_id": 1},
        )

        return [
            membership["album_id"]
            for membership in memberships
        ]

    def is_member(
        self,
        album_id: ObjectId,
        user_id: ObjectId
    ) -> bool:
        return self.find_membership(album_id, user_id) is not None

    def list_members(self, album_id: ObjectId) -> list[dict]:
        return list(
            self.collection.find({"album_id": album_id})
        )

    def remove_member(
        self,
        album_id: ObjectId,
        user_id: ObjectId
    ) -> bool:
        result = self.collection.delete_one({
            "album_id": album_id,
            "user_id": user_id
        })
        return result.deleted_count > 0
