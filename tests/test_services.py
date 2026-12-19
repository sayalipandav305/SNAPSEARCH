from unittest.mock import MagicMock

import pytest
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from backend.app.models.image import ImageDocument
from backend.app.services.event_service import EventService
from backend.app.services.album_service import AlbumService
from backend.app.services.membership_service import MembershipService
from backend.app.services.image_service import ImageService
from backend.app.services.exceptions import (
    ResourceNotFoundError,
    PermissionDeniedError,
    ResourceConflictError,
    InvalidOperationError,
)


def test_event_creation():
    repository = MagicMock()
    service = EventService(repository)

    organizer_id = ObjectId()

    event_id = service.create_event(
        organizer_id=organizer_id,
        name="College Fest",
        description="Annual college event"
    )

    assert event_id == repository.create.return_value
    event = repository.create.call_args.args[0]
    assert event.organizer_id == organizer_id
    assert event.name == "College Fest"


def test_event_access_restricted_to_organizer():
    repository = MagicMock()
    service = EventService(repository)

    organizer_id = ObjectId()
    another_user = ObjectId()
    event_id = ObjectId()

    repository.find_by_id.return_value = {
        "_id": event_id,
        "organizer_id": organizer_id
    }

    with pytest.raises(ResourceNotFoundError):
        service.get_event(event_id, another_user)


def test_album_creation_requires_event_ownership():
    albums = MagicMock()
    events = MagicMock()
    memberships = MagicMock()

    service = AlbumService(albums, events, memberships)

    owner_id = ObjectId()
    another_user = ObjectId()
    event_id = ObjectId()

    events.find_by_id.return_value = {
        "_id": event_id,
        "organizer_id": another_user
    }

    with pytest.raises(PermissionDeniedError):
        service.create_album(
            owner_id=owner_id,
            event_id=event_id,
            name="Fest Photos"
        )

    albums.create.assert_not_called()


def test_album_creation_generates_code():
    albums = MagicMock()
    events = MagicMock()

    service = AlbumService(
        albums,
        events,
        MagicMock()
    )

    owner_id = ObjectId()
    event_id = ObjectId()

    events.find_by_id.return_value = {
        "_id": event_id,
        "organizer_id": owner_id
    }

    service.create_album(
        owner_id=owner_id,
        event_id=event_id,
        name="Fest Photos"
    )

    album = albums.create.call_args.args[0]

    assert album.owner_id == owner_id
    assert album.event_id == event_id
    assert len(album.album_code) == 8
    assert album.album_code.isalnum()


def test_duplicate_album_membership_rejected():
    albums = MagicMock()
    memberships = MagicMock()

    service = MembershipService(albums, memberships)

    user_id = ObjectId()
    album_id = ObjectId()

    albums.find_by_code.return_value = {
        "_id": album_id,
        "owner_id": ObjectId(),
        "status": "active"
    }

    memberships.find_membership.return_value = {
        "_id": ObjectId()
    }

    with pytest.raises(ResourceConflictError):
        service.join_album(user_id, "TEST1234")

    memberships.add_member.assert_not_called()


def test_successful_album_membership():
    albums = MagicMock()
    memberships = MagicMock()

    service = MembershipService(albums, memberships)

    user_id = ObjectId()
    album_id = ObjectId()

    albums.find_by_code.return_value = {
        "_id": album_id,
        "owner_id": ObjectId(),
        "status": "active"
    }

    memberships.find_membership.return_value = None

    service.join_album(user_id, "TEST1234")

    membership = memberships.add_member.call_args.args[0]

    assert membership.album_id == album_id
    assert membership.user_id == user_id
    assert membership.role == "member"




def test_image_upload_checks_album_access():
    image_repository = MagicMock()
    album_service = MagicMock()
    storage_service = MagicMock()
    processing_job_repository = MagicMock()

    image_id = ObjectId()
    image_repository.create.return_value = image_id

    service = ImageService(
        image_repository,
        album_service,
        storage_service,
        processing_job_repository,
    )

    user_id = ObjectId()
    album_id = ObjectId()

    album_service.ensure_access.return_value = {
        "_id": album_id,
        "status": "active",
    }

    storage_service.save_image.return_value = MagicMock(
        storage_key=f"albums/{album_id}/random.jpg",
        original_filename="photo.jpg",
        content_type="image/jpeg",
        size_bytes=1024,
        width=100,
        height=100,
    )

    result = service.store_uploaded_image(
        album_id=album_id,
        user_id=user_id,
        original_filename="photo.jpg",
        file_bytes=b"fake-image-data",
    )

    assert result == image_id

    album_service.ensure_access.assert_called_once_with(
        album_id, user_id
    )

    storage_service.save_image.assert_called_once()
    image_repository.create.assert_called_once()

    saved_image = image_repository.create.call_args.args[0]

    assert saved_image.album_id == album_id
    assert saved_image.uploader_id == user_id
    assert saved_image.content_type == "image/jpeg"
    assert saved_image.metadata["width"] == 100

    processing_job_repository.create_job.assert_called_once()

    job = processing_job_repository.create_job.call_args.args[0]

    assert job.image_id == image_id
    assert job.job_type == "face_detection"
    assert job.status == "pending"


def test_image_upload_rejects_unauthorized_user():
    image_repository = MagicMock()
    album_service = MagicMock()
    storage_service = MagicMock()
    processing_job_repository = MagicMock()

    service = ImageService(
        image_repository,
        album_service,
        storage_service,
        processing_job_repository,
    )

    album_id = ObjectId()
    user_id = ObjectId()

    album_service.ensure_access.side_effect = PermissionDeniedError(
        "Access denied"
    )

    with pytest.raises(PermissionDeniedError):
        service.store_uploaded_image(
            album_id=album_id,
            user_id=user_id,
            original_filename="photo.jpg",
            file_bytes=b"fake-image-data",
        )

    storage_service.save_image.assert_not_called()
    image_repository.create.assert_not_called()
    processing_job_repository.create_job.assert_not_called()


def test_image_upload_cleans_up_file_if_database_fails():
    image_repository = MagicMock()
    album_service = MagicMock()
    storage_service = MagicMock()
    processing_job_repository = MagicMock()

    service = ImageService(
        image_repository,
        album_service,
        storage_service,
        processing_job_repository,
    )

    album_id = ObjectId()
    user_id = ObjectId()

    storage_service.save_image.return_value = MagicMock(
        storage_key=f"albums/{album_id}/random.jpg",
        original_filename="photo.jpg",
        content_type="image/jpeg",
        size_bytes=1024,
        width=100,
        height=100,
    )

    image_repository.create.side_effect = RuntimeError(
        "MongoDB insertion failed"
    )

    with pytest.raises(RuntimeError):
        service.store_uploaded_image(
            album_id=album_id,
            user_id=user_id,
            original_filename="photo.jpg",
            file_bytes=b"fake-image-data",
        )

    storage_service.delete.assert_called_once_with(
        f"albums/{album_id}/random.jpg"
    )

    processing_job_repository.create_job.assert_not_called()


def test_image_upload_rolls_back_if_queue_insertion_fails():
    image_repository = MagicMock()
    album_service = MagicMock()
    storage_service = MagicMock()
    processing_job_repository = MagicMock()

    image_id = ObjectId()
    image_repository.create.return_value = image_id

    service = ImageService(
        image_repository,
        album_service,
        storage_service,
        processing_job_repository,
    )

    album_id = ObjectId()
    user_id = ObjectId()
    storage_key = f"albums/{album_id}/random.jpg"

    storage_service.save_image.return_value = MagicMock(
        storage_key=storage_key,
        original_filename="photo.jpg",
        content_type="image/jpeg",
        size_bytes=1024,
        width=100,
        height=100,
    )

    processing_job_repository.create_job.side_effect = RuntimeError(
        "Queue insertion failed"
    )

    with pytest.raises(RuntimeError, match="Queue insertion failed"):
        service.store_uploaded_image(
            album_id=album_id,
            user_id=user_id,
            original_filename="photo.jpg",
            file_bytes=b"fake-image-data",
        )

    processing_job_repository.delete_by_image_and_type.assert_called_once_with(
        image_id,
        "face_detection",
    )

    image_repository.delete.assert_called_once_with(image_id)

    storage_service.delete.assert_called_once_with(storage_key)


def test_invalid_image_never_reaches_database():
    image_repository = MagicMock()
    album_service = MagicMock()
    storage_service = MagicMock()
    processing_job_repository = MagicMock()

    storage_service.save_image.side_effect = InvalidOperationError(
        "Invalid image"
    )

    service = ImageService(
        image_repository,
        album_service,
        storage_service,
        processing_job_repository,
    )

    with pytest.raises(InvalidOperationError):
        service.store_uploaded_image(
            album_id=ObjectId(),
            user_id=ObjectId(),
            original_filename="fake.jpg",
            file_bytes=b"not-an-image",
        )

    image_repository.create.assert_not_called()
    storage_service.delete.assert_not_called()
    processing_job_repository.create_job.assert_not_called()


def test_list_album_images_checks_access():
    image_repository = MagicMock()
    album_service = MagicMock()

    service = ImageService(
        image_repository,
        album_service,
        MagicMock(),
    )

    album_id = ObjectId()
    user_id = ObjectId()

    service.list_album_images(
        album_id=album_id,
        user_id=user_id,
    )

    album_service.ensure_access.assert_called_once_with(
        album_id, user_id
    )

    image_repository.list_by_album.assert_called_once_with(
        album_id, 0, 20
    )
