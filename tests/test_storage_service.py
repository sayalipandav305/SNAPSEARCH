
from io import BytesIO

import pytest

from PIL import Image

from backend.app.services.storage_service import StorageService
from backend.app.services.exceptions import InvalidOperationError


ALBUM_ID = "65a123456789abcdef123456"


def create_image(format="JPEG", size=(100, 100)):
    buffer = BytesIO()

    image = Image.new("RGB", size, color="blue")
    image.save(buffer, format=format)

    return buffer.getvalue()


@pytest.fixture
def storage(tmp_path):
    return StorageService(
        storage_dir=tmp_path,
        max_size=1024 * 1024,
        max_pixels=40_000_000,
    )


def test_save_valid_jpeg(storage):
    data = create_image("JPEG")

    result = storage.save_image(
        data, ALBUM_ID, "photo.jpg"
    )

    assert result.content_type == "image/jpeg"
    assert result.size_bytes == len(data)
    assert result.width == 100
    assert result.height == 100
    assert result.storage_key.startswith(
        f"albums/{ALBUM_ID}/"
    )
    assert storage.get_path(result.storage_key).exists()


def test_save_valid_png(storage):
    result = storage.save_image(
        create_image("PNG"), ALBUM_ID, "photo.png"
    )

    assert result.content_type == "image/png"


def test_save_valid_webp(storage):
    result = storage.save_image(
        create_image("WEBP"), ALBUM_ID, "photo.webp"
    )

    assert result.content_type == "image/webp"


def test_reject_corrupted_image(storage):
    with pytest.raises(InvalidOperationError):
        storage.save_image(
            b"not-an-image", ALBUM_ID, "bad.jpg"
        )


def test_reject_unsupported_gif(storage):
    with pytest.raises(InvalidOperationError):
        storage.save_image(
            create_image("GIF"), ALBUM_ID, "animation.gif"
        )


def test_reject_empty_upload(storage):
    with pytest.raises(InvalidOperationError):
        storage.save_image(
            b"", ALBUM_ID, "empty.jpg"
        )


def test_reject_oversized_upload(storage):
    data = b"x" * (1024 * 1024 + 1)

    with pytest.raises(InvalidOperationError):
        storage.save_image(
            data, ALBUM_ID, "large.jpg"
        )


def test_reject_excessive_pixel_count(tmp_path):
    storage = StorageService(
        storage_dir=tmp_path,
        max_size=1024 * 1024,
        max_pixels=5000,
    )

    with pytest.raises(InvalidOperationError):
        storage.save_image(
            create_image("JPEG", (100, 100)),
            ALBUM_ID,
            "large_dimensions.jpg",
        )


def test_reject_invalid_album_id(storage):
    with pytest.raises(InvalidOperationError):
        storage.save_image(
            create_image(),
            "../outside",
            "photo.jpg",
        )


def test_generated_filename_is_random(storage):
    first = storage.save_image(
        create_image(), ALBUM_ID, "photo.jpg"
    )

    second = storage.save_image(
        create_image(), ALBUM_ID, "photo.jpg"
    )

    assert first.storage_key != second.storage_key


def test_delete_stored_image(storage):
    result = storage.save_image(
        create_image(), ALBUM_ID, "photo.jpg"
    )

    assert storage.delete(result.storage_key) is True
    assert storage.delete(result.storage_key) is False


def test_reject_path_traversal(storage):
    with pytest.raises(InvalidOperationError):
        storage.get_path("../../outside.jpg")
