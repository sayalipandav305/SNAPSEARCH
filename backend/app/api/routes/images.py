
from bson import ObjectId
from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)

from backend.app.api.deps import get_current_user
from backend.app.core.config import settings
from backend.app.services.exceptions import (
    InvalidOperationError,
    PermissionDeniedError,
    ResourceNotFoundError,
)
from backend.app.services.image_service import ImageService


router = APIRouter()


@router.post(
    "/albums/{album_id}/images",
    status_code=status.HTTP_202_ACCEPTED,
)
async def upload_album_image(
    album_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    # Validate album ID before accessing MongoDB.
    if not ObjectId.is_valid(album_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid album ID.",
        )

    # Read at most the configured limit plus one byte.
    file_bytes = await file.read(
        settings.max_image_size_bytes + 1
    )

    if len(file_bytes) > settings.max_image_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image exceeds the maximum allowed size.",
        )

    try:
        image_id = ImageService().store_uploaded_image(
            album_id=ObjectId(album_id),
            user_id=current_user["_id"],
            original_filename=file.filename or "upload",
            file_bytes=file_bytes,
        )

    except ResourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except PermissionDeniedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except InvalidOperationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    finally:
        await file.close()

    return {
        "message": "Image uploaded successfully. Face detection has been queued.",
        "image_id": str(image_id),
        "album_id": album_id,
        "processing_status": "pending",
    }
