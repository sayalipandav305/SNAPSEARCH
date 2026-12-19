
import os
import uuid
import warnings

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Optional

from PIL import Image, UnidentifiedImageError, ImageFile

from backend.app.core.config import settings
from backend.app.services.exceptions import InvalidOperationError


@dataclass(frozen=True)
class StoredImage:
    storage_key: str
    content_type: str
    size_bytes: int
    width: int
    height: int
    original_filename: str


class StorageService:

    ALLOWED_FORMATS = {
        "JPEG": ("image/jpeg", "jpg"),
        "PNG": ("image/png", "png"),
        "WEBP": ("image/webp", "webp"),
    }

    def __init__(
        self,
        storage_dir: Optional[Path] = None,
        max_size: Optional[int] = None,
        max_pixels: Optional[int] = None,
    ):
        self.storage_dir = Path(
            storage_dir or settings.image_storage_dir
        ).resolve()

        self.max_size = (
            max_size
            if max_size is not None
            else settings.max_image_size_bytes
        )

        self.max_pixels = (
            max_pixels
            if max_pixels is not None
            else settings.max_image_pixels
        )

    @staticmethod
    def _sanitize_filename(filename: str) -> str:
        filename = Path(filename or "upload").name

        filename = "".join(
            char for char in filename
            if char.isprintable() and char not in "\x00"
        )

        return filename[:255] or "upload"

    def _safe_path(self, storage_key: str) -> Path:
        path = (self.storage_dir / storage_key).resolve()

        if not path.is_relative_to(self.storage_dir):
            raise InvalidOperationError(
                "Invalid storage path."
            )

        return path

    def save_image(
        self,
        data: bytes,
        album_id: str,
        original_filename: str,
    ) -> StoredImage:

        if not data:
            raise InvalidOperationError("Empty image upload.")

        if len(data) > self.max_size:
            raise InvalidOperationError(
                "Image exceeds the maximum allowed size."
            )

        if not album_id or not all(
            char in "0123456789abcdefABCDEF"
            for char in album_id
        ):
            raise InvalidOperationError("Invalid album identifier.")

        try:
            with warnings.catch_warnings():
                warnings.simplefilter(
                    "error", Image.DecompressionBombWarning
                )

                with Image.open(BytesIO(data)) as image:
                    image_format = image.format
                    width, height = image.size

                    if image_format not in self.ALLOWED_FORMATS:
                        raise InvalidOperationError(
                            "Unsupported image format."
                        )

                    if width <= 0 or height <= 0:
                        raise InvalidOperationError(
                            "Invalid image dimensions."
                        )

                    if width * height > self.max_pixels:
                        raise InvalidOperationError(
                            "Image exceeds the maximum pixel limit."
                        )

                    image.verify()

                with Image.open(BytesIO(data)) as image:
                    image.load()

        except InvalidOperationError:
            raise
        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
        ) as exc:
            raise InvalidOperationError(
                "Invalid or corrupted image."
            ) from exc

        content_type, extension = self.ALLOWED_FORMATS[image_format]

        safe_filename = self._sanitize_filename(
            original_filename
        )

        generated_filename = (
            f"{uuid.uuid4().hex}.{extension}"
        )

        storage_key = (
            f"albums/{album_id}/{generated_filename}"
        )

        destination = self._safe_path(storage_key)

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temporary_path = destination.with_name(
            destination.name + ".tmp"
        )

        try:
            with open(temporary_path, "xb") as file:
                file.write(data)
                file.flush()
                os.fsync(file.fileno())

            os.replace(temporary_path, destination)

        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise

        return StoredImage(
            storage_key=storage_key,
            content_type=content_type,
            size_bytes=len(data),
            width=width,
            height=height,
            original_filename=safe_filename,
        )

    def delete(self, storage_key: str) -> bool:
        path = self._safe_path(storage_key)

        if not path.is_file():
            return False

        path.unlink()
        return True

    def get_path(self, storage_key: str) -> Path:
        path = self._safe_path(storage_key)

        if not path.is_file():
            raise InvalidOperationError(
                "Stored image does not exist."
            )

        return path
