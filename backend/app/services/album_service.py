import secrets

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from backend.app.models.album import AlbumDocument
from backend.app.repositories.album_repository import AlbumRepository
from backend.app.repositories.event_repository import EventRepository
from backend.app.repositories.album_membership_repository import (
    AlbumMembershipRepository
)
from backend.app.services.exceptions import (
    ResourceNotFoundError,
    PermissionDeniedError,
    ResourceConflictError
)


class AlbumService:

    def __init__(
        self,
        album_repository=None,
        event_repository=None,
        membership_repository=None
    ):
        self.albums = album_repository or AlbumRepository()
        self.events = event_repository or EventRepository()
        self.memberships = (
            membership_repository or AlbumMembershipRepository()
        )

    def create_album(
        self,
        owner_id: ObjectId,
        event_id: ObjectId,
        name: str
    ) -> ObjectId:
        event = self.events.find_by_id(event_id)

        if not event:
            raise ResourceNotFoundError("Event not found.")

        if event["organizer_id"] != owner_id:
            raise PermissionDeniedError(
                "Only the event organizer can create albums."
            )

        for _ in range(5):
            code = secrets.token_hex(4).upper()

            album = AlbumDocument(
                event_id=event_id,
                owner_id=owner_id,
                album_code=code,
                name=name
            )

            try:
                return self.albums.create(album)
            except DuplicateKeyError:
                continue

        raise ResourceConflictError(
            "Could not generate a unique album code."
        )

    def get_album(self, album_id: ObjectId) -> dict:
        album = self.albums.find_by_id(album_id)

        if not album:
            raise ResourceNotFoundError("Album not found.")

        return album

    def ensure_access(
        self,
        album_id: ObjectId,
        user_id: ObjectId
    ) -> dict:
        album = self.get_album(album_id)

        if album["status"] != "active":
            raise ResourceNotFoundError("Album not found.")

        is_owner = album["owner_id"] == user_id
        is_member = self.memberships.is_member(album_id, user_id)

        if not is_owner and not is_member:
            raise PermissionDeniedError(
                "You do not have access to this album."
            )

        return album
