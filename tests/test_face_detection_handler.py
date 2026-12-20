
import asyncio
from unittest.mock import MagicMock, patch

import pytest
from bson import ObjectId

from backend.app.workers.handlers.face_detection_handler import (
    FaceDetectionJobHandler,
)


@pytest.fixture
def dependencies():
    image_repository = MagicMock()
    detection_repository = MagicMock()
    storage_service = MagicMock()
    detection_service = MagicMock()
    embedding_repository = MagicMock()
    embedding_service = MagicMock()
    vector_service = MagicMock()

    image_id = ObjectId()
    uploader_id = ObjectId()
    album_id = ObjectId()

    image_repository.find_by_id.return_value = {
        "_id": image_id,
        "uploader_id": uploader_id,
        "album_id": album_id,
        "storage_key": "albums/test/image.jpg",
    }

    image_repository.update_processing_status.return_value = True
    storage_service.get_path.return_value = "/tmp/image.jpg"

    detection_repository.create.return_value = ObjectId()

    embedding_repository.create.return_value = ObjectId()
    embedding_repository.list_by_image.return_value = []

    embedding_service.MODEL_NAME = "Facenet512"
    embedding_service.MODEL_VERSION = "1.0"
    embedding_service.generate_embedding.return_value = [0.1] * 512

    return {
        "image_repository": image_repository,
        "detection_repository": detection_repository,
        "storage_service": storage_service,
        "detection_service": detection_service,
        "embedding_repository": embedding_repository,
        "embedding_service": embedding_service,
        "vector_service": vector_service,
        "image_id": image_id,
        "uploader_id": uploader_id,
        "album_id": album_id,
    }


@pytest.fixture
def handler(dependencies):
    return FaceDetectionJobHandler(
        image_repository=dependencies["image_repository"],
        detection_repository=dependencies["detection_repository"],
        storage_service=dependencies["storage_service"],
        detection_service=dependencies["detection_service"],
        embedding_repository=dependencies["embedding_repository"],
        embedding_service=dependencies["embedding_service"],
        vector_service=dependencies["vector_service"],
    )


def run_detection_in_thread(func, *args):
    """Run the mocked background operation synchronously in tests."""
    return func(*args)


def test_successful_face_detection(handler, dependencies):
    dependencies["detection_service"].detect_faces.return_value = [
        {
            "bounding_box": {
                "x": 100,
                "y": 120,
                "width": 150,
                "height": 180,
            },
            "confidence": 0.98,
            "model_name": "retinaface",
            "model_version": "0.0.19",
        }
    ]

    with patch(
        "backend.app.workers.handlers.face_detection_handler.asyncio.to_thread",
        side_effect=run_detection_in_thread,
    ):
        asyncio.run(
            handler({"image_id": str(dependencies["image_id"])})
        )

    image_repository = dependencies["image_repository"]
    detection_repository = dependencies["detection_repository"]
    embedding_repository = dependencies["embedding_repository"]
    embedding_service = dependencies["embedding_service"]
    vector_service = dependencies["vector_service"]

    image_repository.update_processing_status.assert_any_call(
        dependencies["image_id"], "processing"
    )
    image_repository.update_processing_status.assert_any_call(
        dependencies["image_id"], "completed"
    )

    assert image_repository.update_processing_status.call_count == 2

    detection_repository.create.assert_called_once()

    saved_detection = detection_repository.create.call_args.args[0]

    assert saved_detection.image_id == dependencies["image_id"]
    assert saved_detection.bounding_box.x == 100
    assert saved_detection.bounding_box.y == 120
    assert saved_detection.bounding_box.width == 150
    assert saved_detection.bounding_box.height == 180
    assert saved_detection.confidence_score == 0.98
    assert saved_detection.model_name == "retinaface"
    assert saved_detection.model_version == "0.0.19"

    embedding_service.generate_embedding.assert_called_once_with(
        "/tmp/image.jpg",
        {
            "x": 100,
            "y": 120,
            "width": 150,
            "height": 180,
        },
    )

    vector_service.upsert_face_vector.assert_called_once()

    embedding_repository.create.assert_called_once()
    detection_repository.update_vector_reference.assert_called_once()


def test_zero_faces_completes_image(handler, dependencies):
    dependencies["detection_service"].detect_faces.return_value = []

    with patch(
        "backend.app.workers.handlers.face_detection_handler.asyncio.to_thread",
        side_effect=run_detection_in_thread,
    ):
        asyncio.run(
            handler({"image_id": str(dependencies["image_id"])})
        )

    detection_repository = dependencies["detection_repository"]
    image_repository = dependencies["image_repository"]

    detection_repository.create.assert_not_called()
    dependencies["embedding_repository"].create.assert_not_called()
    dependencies["vector_service"].upsert_face_vector.assert_not_called()

    image_repository.update_processing_status.assert_any_call(
        dependencies["image_id"], "completed"
    )


def test_invalid_image_id_raises_error(handler):
    with pytest.raises(ValueError, match="Invalid image ID"):
        asyncio.run(handler({"image_id": "invalid-id"}))


def test_missing_image_raises_error(handler, dependencies):
    dependencies["image_repository"].find_by_id.return_value = None

    with pytest.raises(ValueError, match="Image not found"):
        asyncio.run(
            handler({"image_id": str(dependencies["image_id"])})
        )

    dependencies["image_repository"].update_processing_status.assert_not_called()


def test_detection_error_propagates(handler, dependencies):
    dependencies["detection_service"].detect_faces.side_effect = RuntimeError(
        "Detection failed"
    )

    with patch(
        "backend.app.workers.handlers.face_detection_handler.asyncio.to_thread",
        side_effect=run_detection_in_thread,
    ):
        with pytest.raises(RuntimeError, match="Detection failed"):
            asyncio.run(
                handler({"image_id": str(dependencies["image_id"])})
            )

    dependencies["image_repository"].update_processing_status.assert_called_once_with(
        dependencies["image_id"], "processing"
    )
