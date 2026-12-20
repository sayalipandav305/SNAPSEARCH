
import asyncio
import tempfile
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from PIL import Image, UnidentifiedImageError

from backend.app.api.deps import get_current_user
from backend.app.core.config import settings
from backend.app.models.face_profile import FaceProfileDocument
from backend.app.repositories.face_profile_repository import (
    FaceProfileRepository,
)
from backend.app.services.face_detection_service import FaceDetectionService
from backend.app.services.face_embedding_service import FaceEmbeddingService

from bson import ObjectId
from fastapi import Query
from qdrant_client import models

from backend.app.repositories.album_membership_repository import (
    AlbumMembershipRepository,
)
from backend.app.repositories.face_detection_repository import (
    FaceDetectionRepository,
)
from backend.app.repositories.image_repository import ImageRepository


router = APIRouter()


@router.post("/faces/register", status_code=status.HTTP_200_OK)
async def register_face(
    request: Request,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    file_bytes = await file.read(settings.max_image_size_bytes + 1)

    try:
        # Validate uploaded file.
        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="Please upload a selfie.",
            )

        if len(file_bytes) > settings.max_image_size_bytes:
            raise HTTPException(
                status_code=413,
                detail="Image exceeds the maximum allowed size.",
            )

        # Validate actual image content.
        try:
            with Image.open(BytesIO(file_bytes)) as image:
                image_format = image.format
                width, height = image.size
                image.verify()

            if image_format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(
                    status_code=400,
                    detail="Only JPEG, PNG and WEBP images are supported.",
                )

            if (
                width <= 0
                or height <= 0
                or width * height > settings.max_image_pixels
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid image dimensions.",
                )

        except HTTPException:
            raise

        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            Image.DecompressionBombError,
        ) as exc:
            raise HTTPException(
                status_code=400,
                detail="Invalid or corrupted image.",
            ) from exc

        # Store selfie temporarily.
        # It is not added to an event album.
        suffix = {
            "JPEG": ".jpg",
            "PNG": ".png",
            "WEBP": ".webp",
        }[image_format]

        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False,
        ) as temporary_file:
            temporary_file.write(file_bytes)
            temporary_path = Path(temporary_file.name)

        try:
            detection_service = FaceDetectionService()
            embedding_service = FaceEmbeddingService()

            # Detect exactly one face.
            detections = await asyncio.to_thread(
                detection_service.detect_faces,
                temporary_path,
            )

            if len(detections) != 1:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Please upload a clear selfie containing "
                        "exactly one detectable face."
                    ),
                )

            face = detections[0]

            # Generate 512-dimensional Facenet512 embedding.
            embedding = await asyncio.to_thread(
                embedding_service.generate_embedding,
                temporary_path,
                face["bounding_box"],
            )

        finally:
            temporary_path.unlink(missing_ok=True)

        # Reuse the Qdrant client owned by the application worker.
        vector_service = getattr(
            request.app.state,
            "qdrant_service",
            None,
        )

        if vector_service is None:
            raise HTTPException(
                status_code=503,
                detail="Face vector storage is unavailable.",
            )

        user_id = current_user["_id"]
        model_name = embedding_service.MODEL_NAME
        model_version = embedding_service.MODEL_VERSION

        repository = FaceProfileRepository()

        # Check whether the user already has a profile
        # for this face recognition model.
        existing_profile = repository.find_by_user_and_model(
            user_id,
            model_name,
            model_version,
        )

        vector_id = str(uuid4())

        # Store the new embedding in Qdrant first.
        await asyncio.to_thread(
            vector_service.upsert_face_vector,
            vector_id,
            embedding,
            {
                "user_id": str(user_id),
                "model_name": model_name,
                "model_version": model_version,
                "type": "registered_face_profile",
            },
        )

        confidence = face.get("confidence")

        quality_score = (
            max(0.0, min(1.0, float(confidence)))
            if confidence is not None
            else None
        )

        old_vector_id = None

        # Persist the new vector reference in MongoDB.
        try:
            if existing_profile:
                old_vector_id = existing_profile["vector_reference"]

                updated = repository.update_vector_reference(
                    existing_profile["_id"],
                    vector_id,
                    quality_score,
                )

                if not updated:
                    raise RuntimeError(
                        "Could not update the existing face profile."
                    )

                profile_id = existing_profile["_id"]

            else:
                profile = FaceProfileDocument(
                    user_id=user_id,
                    model_name=model_name,
                    model_version=model_version,
                    vector_reference=vector_id,
                    quality_score=quality_score,
                )

                profile_id = repository.create(profile)

        except Exception:
            # MongoDB persistence failed.
            # Attempt to remove the newly created Qdrant vector.
            try:
                await asyncio.to_thread(
                    vector_service.delete_face_vector,
                    vector_id,
                )
            except Exception:
                pass

            raise

        # MongoDB now points to the new vector.
        # Remove the previous vector only after successful persistence.
        if old_vector_id and old_vector_id != vector_id:
            try:
                await asyncio.to_thread(
                    vector_service.delete_face_vector,
                    old_vector_id,
                )
            except Exception:
                # Keep the new profile valid even if old-vector
                # cleanup fails. Orphan cleanup can happen later.
                pass

        return {
            "message": "Face registered successfully.",
            "profile_id": str(profile_id),
            "model": model_name,
            "model_version": model_version,
            "embedding_dimensions": len(embedding),
            "quality_score": quality_score,
        }

    finally:
        await file.close()



@router.post("/faces/match")
async def match_faces(
    request: Request,
    limit: int = Query(default=50, ge=1, le=100),
    min_similarity: float = Query(default=0.0, ge=0.0, le=1.0),
    album_id: str | None = Query(default=None),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user["_id"]

    # Retrieve the user's registered face profile.
    embedding_service = FaceEmbeddingService()

    profile_repository = FaceProfileRepository()

    profile = await asyncio.to_thread(
        profile_repository.find_by_user_and_model,
        user_id,
        embedding_service.MODEL_NAME,
        embedding_service.MODEL_VERSION,
    )

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Please register your face before searching.",
        )

    # Reuse the application's shared Qdrant client.
    vector_service = getattr(
        request.app.state,
        "qdrant_service",
        None,
    )

    if vector_service is None:
        raise HTTPException(
            status_code=503,
            detail="Face vector storage is unavailable.",
        )

    # Retrieve the registered face embedding.
    query_embedding = await asyncio.to_thread(
        vector_service.get_face_vector,
        profile["vector_reference"],
    )

    if query_embedding is None:
        raise HTTPException(
            status_code=409,
            detail="Registered face vector is missing. Please register again.",
        )

    # Retrieve albums the user is authorized to access.
    membership_repository = AlbumMembershipRepository()

    authorized_album_ids = await asyncio.to_thread(
        membership_repository.list_album_ids_by_user,
        user_id,
    )

    authorized_album_ids = list(set(authorized_album_ids))

    if album_id is not None:
        if not ObjectId.is_valid(album_id):
            raise HTTPException(
                status_code=400,
                detail="Invalid album ID.",
            )

        requested_album_id = ObjectId(album_id)

        if requested_album_id not in authorized_album_ids:
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this album.",
            )

        authorized_album_ids = [requested_album_id]

    if not authorized_album_ids:
        return {
            "message": "You have not joined any albums yet.",
            "total_matches": 0,
            "results": [],
        }

    # Search only event-face vectors from authorized albums.
    # Registered profile vectors do not have album_id and are excluded.
    query_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="album_id",
                match=models.MatchAny(
                    any=[
                        str(album_id)
                        for album_id in authorized_album_ids
                    ]
                ),
            ),
            models.FieldCondition(
                key="model_name",
                match=models.MatchValue(
                    value=embedding_service.MODEL_NAME
                ),
            ),
        ]
    )

    points = await asyncio.to_thread(
        vector_service.search_faces,
        query_embedding,
        limit,
        query_filter,
    )

    image_repository = ImageRepository()
    detection_repository = FaceDetectionRepository()

    # Keep only the highest-scoring face match per image.
    image_matches = {}

    authorized_album_set = set(authorized_album_ids)

    for point in points:
        score = float(point.score)

        if score < min_similarity:
            continue

        payload = point.payload or {}

        image_id_value = payload.get("image_id")
        detection_id_value = payload.get("face_detection_id")
        payload_album_id = payload.get("album_id")

        if not image_id_value or not detection_id_value:
            continue

        if not ObjectId.is_valid(image_id_value):
            continue

        if not ObjectId.is_valid(detection_id_value):
            continue

        if not ObjectId.is_valid(payload_album_id or ""):
            continue

        image_id = ObjectId(image_id_value)
        detection_id = ObjectId(detection_id_value)
        payload_album_object_id = ObjectId(payload_album_id)

        # Defense in depth: verify the album against MongoDB membership.
        if payload_album_object_id not in authorized_album_set:
            continue

        image = await asyncio.to_thread(
            image_repository.find_by_id,
            image_id,
        )

        if image is None:
            continue

        # Confirm that the image actually belongs to the authorized album.
        if image["album_id"] != payload_album_object_id:
            continue

        detection = await asyncio.to_thread(
            detection_repository.find_by_id,
            detection_id,
        )

        if detection is None or detection["image_id"] != image_id:
            continue

        existing_match = image_matches.get(str(image_id))

        if existing_match is None or score > existing_match["similarity_score"]:
            image_matches[str(image_id)] = {
                "image_id": str(image_id),
                "album_id": str(image["album_id"]),
                "face_detection_id": str(detection_id),
                "similarity_score": round(score, 4),
                "bounding_box": detection["bounding_box"],
                "processing_status": image["processing_status"],
            }

    results = sorted(
        image_matches.values(),
        key=lambda result: result["similarity_score"],
        reverse=True,
    )

    return {
        "message": "Face matching completed.",
        "model": embedding_service.MODEL_NAME,
        "total_matches": len(results),
        "min_similarity": min_similarity,
        "results": results,
    }
