from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from backend.app.models.album_membership import AlbumMembershipDocument
from backend.app.repositories.album_repository import AlbumRepository
from backend.app.repositories.album_membership_repository import (
    AlbumMembershipRepository
)
from backend.app.services.exceptions import (
    ResourceNotFoundError,
    ResourceConflictError,
    InvalidOperationError
)


class MembershipService:

    def __init__(
        self,
        album_repository=None,
        membership_repository=None
    ):
        self.albums = album_repository or AlbumRepository()
        self.memberships = (
            membership_repository or AlbumMembershipRepository()
        )

    def join_album(
        self,
        user_id: ObjectId,
        album_code: str
    ) -> ObjectId:
        album = self.albums.find_by_code(album_code)

        if not album:
            raise ResourceNotFoundError("Album not found.")

        if album["owner_id"] == user_id:
            raise InvalidOperationError(
                "Album owners already have access."
            )

        existing = self.memberships.find_membership(
            album["_id"], user_id
        )

        if existing:
            raise ResourceConflictError(
                "You have already joined this album."
            )

        membership = AlbumMembershipDocument(
            album_id=album["_id"],
            user_id=user_id,
            role="member"
        )

        try:
            return self.memberships.add_member(membership)
        except DuplicateKeyError:
            raise ResourceConflictError(
                "You have already joined this album."
            )
