from uuid import uuid4

import pytest
from bson import ObjectId

from backend.app.db.mongo import get_database
from backend.app.models.image import ImageDocument
from backend.app.repositories.image_repository import ImageRepository


@pytest.fixture
def image_repository():
    collection = get_database()[f"images_test_{uuid4().hex}"]
    yield ImageRepository(collection)
    collection.drop()


def make_image():
    return ImageDocument(
        album_id=ObjectId(),
        uploader_id=ObjectId(),
        storage_key="albums/test/photo.jpg",
        original_filename="photo.jpg",
        content_type="image/jpeg",
        size_bytes=1024,
    )


def test_update_processing_status(image_repository):
    image = make_image()
    image_id = image_repository.create(image)

    updated = image_repository.update_processing_status(
        image_id,
        "processing",
    )

    saved = image_repository.find_by_id(image_id)

    assert updated is True
    assert saved["processing_status"] == "processing"
    assert saved["updated_at"] is not None


def test_update_processing_status_to_same_value(image_repository):
    image = make_image()
    image_id = image_repository.create(image)

    updated = image_repository.update_processing_status(
        image_id,
        "pending",
    )

    assert updated is True


def test_update_processing_status_for_missing_image(image_repository):
    updated = image_repository.update_processing_status(
        ObjectId(),
        "processing",
    )

    assert updated is False
