from pymongo import ASCENDING, DESCENDING

from backend.app.db.mongo import get_database


def create_index_if_missing(collection, keys, **options):
    """
    Create an index only when an equivalent index
    does not already exist.
    """
    existing_indexes = list(collection.list_indexes())

    expected_keys = list(keys)

    for index in existing_indexes:
        if (
            list(index["key"].items()) == expected_keys
            and index.get("unique", False) == options.get("unique", False)
        ):
            return index["name"]

    return collection.create_index(keys, **options)


def initialize_indexes() -> None:
    db = get_database()

    # Users
    create_index_if_missing(
        db.users,
        [("email", ASCENDING)],
        unique=True,
        name="uq_users_email"
    )

    # Events
    create_index_if_missing(
        db.events,
        [("organizer_id", ASCENDING), ("created_at", DESCENDING)],
        name="idx_events_organizer_created"
    )

    # Albums
    create_index_if_missing(
        db.albums,
        [("album_code", ASCENDING)],
        unique=True,
        name="uq_albums_code"
    )
    create_index_if_missing(
        db.albums,
        [("event_id", ASCENDING)],
        name="idx_albums_event"
    )
    create_index_if_missing(
        db.albums,
        [("owner_id", ASCENDING)],
        name="idx_albums_owner"
    )

    # Album memberships
    create_index_if_missing(
        db.album_members,
        [("album_id", ASCENDING), ("user_id", ASCENDING)],
        unique=True,
        name="uq_album_membership"
    )
    create_index_if_missing(
        db.album_members,
        [("user_id", ASCENDING)],
        name="idx_album_members_user"
    )

    # Images
    create_index_if_missing(
        db.images,
        [("album_id", ASCENDING), ("created_at", DESCENDING)],
        name="idx_images_album_created"
    )
    create_index_if_missing(
        db.images,
        [("uploader_id", ASCENDING)],
        name="idx_images_uploader"
    )

    # Face profiles
    create_index_if_missing(
        db.face_profiles,
        [
            ("user_id", ASCENDING),
            ("model_name", ASCENDING),
            ("model_version", ASCENDING)
        ],
        name="idx_face_profiles_user_model"
    )

    # Face detections
    create_index_if_missing(
        db.face_detections,
        [("image_id", ASCENDING)],
        name="idx_face_detections_image"
    )
    create_index_if_missing(
        db.face_detections,
        [("user_id", ASCENDING), ("image_id", ASCENDING)],
        name="idx_face_detections_user_image"
    )

    # Image embeddings
    create_index_if_missing(
        db.image_embeddings,
        [
            ("image_id", ASCENDING),
            ("model_name", ASCENDING),
            ("model_version", ASCENDING)
        ],
        unique=True,
        name="uq_image_embedding_model"
    )

    # Processing jobs
    create_index_if_missing(
        db.processing_jobs,
        [
            ("image_id", ASCENDING),
            ("job_type", ASCENDING),
        ],
        unique=True,
        name="uq_processing_jobs_image_type",
    )

    create_index_if_missing(
        db.processing_jobs,
        [
            ("status", ASCENDING),
            ("available_at", ASCENDING),
            ("priority", DESCENDING),
            ("created_at", ASCENDING),
        ],
        name="idx_processing_jobs_claim",
    )

    create_index_if_missing(
        db.processing_jobs,
        [
            ("status", ASCENDING),
            ("lease_expires_at", ASCENDING),
        ],
        name="idx_processing_jobs_lease",
    )

    # Face embeddings
    create_index_if_missing(
        db.face_embeddings,
        [("image_id", ASCENDING)],
        name="idx_face_embeddings_image",
    )

    create_index_if_missing(
        db.face_embeddings,
        [("face_detection_id", ASCENDING)],
        unique=True,
        name="uq_face_embedding_detection",
    )

    create_index_if_missing(
        db.face_embeddings,
        [("vector_id", ASCENDING)],
        unique=True,
        name="uq_face_embedding_vector",
    )


    create_index_if_missing(
        db.users,
        [("google_id", ASCENDING)],
        unique=True,
        sparse=True,
        name="uq_users_google_id",
    )
