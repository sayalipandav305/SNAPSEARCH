from uuid import uuid4

import pytest
from bson import ObjectId

from backend.app.db.mongo import get_database
from backend.app.models.face_detection import (
    BoundingBox,
    FaceDetectionDocument,
)
from backend.app.models.face_profile import FaceProfileDocument
from backend.app.repositories.face_detection_repository import (
    FaceDetectionRepository,
)
from backend.app.repositories.face_profile_repository import (
    FaceProfileRepository,
)


@pytest.fixture
def detection_repository():
    collection = get_database()[f"face_detections_test_{uuid4().hex}"]
    yield FaceDetectionRepository(collection)
    collection.drop()


@pytest.fixture
def profile_repository():
    collection = get_database()[f"face_profiles_test_{uuid4().hex}"]
    yield FaceProfileRepository(collection)
    collection.drop()


def make_detection(image_id=None, user_id=None):
    return FaceDetectionDocument(
        image_id=image_id or ObjectId(),
        user_id=user_id,
        bounding_box=BoundingBox(
            x=10,
            y=20,
            width=100,
            height=120,
        ),
        model_name="FaceNet512",
        model_version="1.0",
    )


def make_profile(user_id=None):
    return FaceProfileDocument(
        user_id=user_id or ObjectId(),
        model_name="FaceNet512",
        model_version="1.0",
        vector_reference="vectors/test-vector-1",
        quality_score=0.95,
    )


# Face detection repository tests

def test_create_and_find_detection(detection_repository):
    detection = make_detection()
    detection_id = detection_repository.create(detection)

    saved = detection_repository.find_by_id(detection_id)

    assert saved is not None
    assert saved["image_id"] == detection.image_id
    assert saved["model_name"] == "FaceNet512"
    assert saved["bounding_box"]["width"] == 100


def test_list_detections_by_image(detection_repository):
    image_id = ObjectId()

    detection_repository.create(make_detection(image_id))
    detection_repository.create(make_detection(image_id))
    detection_repository.create(make_detection())

    results = detection_repository.list_by_image(image_id)

    assert len(results) == 2
    assert all(item["image_id"] == image_id for item in results)


def test_list_detections_by_user(detection_repository):
    user_id = ObjectId()

    detection_repository.create(make_detection(user_id=user_id))
    detection_repository.create(make_detection(user_id=user_id))
    detection_repository.create(make_detection(user_id=ObjectId()))

    results = detection_repository.list_by_user(user_id)

    assert len(results) == 2
    assert all(item["user_id"] == user_id for item in results)


def test_delete_detections_by_image(detection_repository):
    image_id = ObjectId()

    detection_repository.create(make_detection(image_id))
    detection_repository.create(make_detection(image_id))
    detection_repository.create(make_detection())

    deleted_count = detection_repository.delete_by_image(image_id)

    assert deleted_count == 2
    assert detection_repository.list_by_image(image_id) == []


# Face profile repository tests

def test_create_and_find_profile(profile_repository):
    profile = make_profile()
    profile_id = profile_repository.create(profile)

    saved = profile_repository.find_by_id(profile_id)

    assert saved is not None
    assert saved["user_id"] == profile.user_id
    assert saved["model_name"] == "FaceNet512"
    assert saved["vector_reference"] == "vectors/test-vector-1"


def test_find_profile_by_user_and_model(profile_repository):
    user_id = ObjectId()

    profile_repository.create(make_profile(user_id))

    saved = profile_repository.find_by_user_and_model(
        user_id,
        "FaceNet512",
        "1.0",
    )

    assert saved is not None
    assert saved["user_id"] == user_id


def test_profile_lookup_respects_model_version(profile_repository):
    user_id = ObjectId()

    profile = make_profile(user_id)
    profile_repository.create(profile)

    result = profile_repository.find_by_user_and_model(
        user_id,
        "FaceNet512",
        "2.0",
    )

    assert result is None


def test_list_profiles_by_user(profile_repository):
    user_id = ObjectId()

    profile_repository.create(make_profile(user_id))
    profile_repository.create(make_profile(user_id))
    profile_repository.create(make_profile(ObjectId()))

    results = profile_repository.list_by_user(user_id)

    assert len(results) == 2
    assert all(item["user_id"] == user_id for item in results)


def test_update_profile_vector_reference(profile_repository):
    profile = make_profile()
    profile_id = profile_repository.create(profile)

    updated = profile_repository.update_vector_reference(
        profile_id,
        "vectors/updated-vector",
        quality_score=0.88,
    )

    saved = profile_repository.find_by_id(profile_id)

    assert updated is True
    assert saved["vector_reference"] == "vectors/updated-vector"
    assert saved["quality_score"] == 0.88


def test_delete_profile(profile_repository):
    profile_id = profile_repository.create(make_profile())

    assert profile_repository.delete(profile_id) is True
    assert profile_repository.find_by_id(profile_id) is None


def test_delete_missing_profile_returns_false(profile_repository):
    assert profile_repository.delete(ObjectId()) is False
