
from unittest.mock import patch

import pytest
from deepface.modules.exceptions import FaceNotDetected

from backend.app.services.face_detection_service import FaceDetectionService


@pytest.fixture
def service():
    return FaceDetectionService()


@pytest.fixture
def image_path(tmp_path):
    path = tmp_path / "test_image.jpg"
    path.write_bytes(b"test-image")
    return path


def make_face(x=100, y=120, width=150, height=180, confidence=0.98):
    return {
        "facial_area": {
            "x": x,
            "y": y,
            "w": width,
            "h": height,
        },
        "confidence": confidence,
    }


def test_detect_single_face(service, image_path):
    with patch(
        "backend.app.services.face_detection_service.DeepFace.extract_faces",
        return_value=[make_face()],
    ) as mock_extract:

        results = service.detect_faces(image_path)

    assert len(results) == 1
    assert results[0]["bounding_box"] == {
        "x": 100,
        "y": 120,
        "width": 150,
        "height": 180,
    }
    assert results[0]["confidence"] == 0.98

    mock_extract.assert_called_once()
    assert mock_extract.call_args.kwargs["enforce_detection"] is True


def test_detect_multiple_faces(service, image_path):
    faces = [
        make_face(x=100),
        make_face(x=300),
        make_face(x=500),
    ]

    with patch(
        "backend.app.services.face_detection_service.DeepFace.extract_faces",
        return_value=faces,
    ):
        results = service.detect_faces(image_path)

    assert len(results) == 3


def test_no_face_returns_empty_list(service, image_path):
    with patch(
        "backend.app.services.face_detection_service.DeepFace.extract_faces",
        side_effect=FaceNotDetected("No face detected"),
    ):
        results = service.detect_faces(image_path)

    assert results == []


def test_unexpected_model_error_is_propagated(service, image_path):
    with patch(
        "backend.app.services.face_detection_service.DeepFace.extract_faces",
        side_effect=RuntimeError("Model inference failed"),
    ):
        with pytest.raises(RuntimeError, match="Model inference failed"):
            service.detect_faces(image_path)


def test_missing_image_raises_error(service, tmp_path):
    missing_path = tmp_path / "missing.jpg"

    with pytest.raises(FileNotFoundError):
        service.detect_faces(missing_path)
