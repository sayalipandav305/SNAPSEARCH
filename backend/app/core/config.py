from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "SnapSearch AI"
    app_version: str = "2.0.0"


    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "face_matching"

    jwt_secret_key: str = ""
    jwt_access_token_expire_minutes: int = 30
    google_client_id: str = ""

    image_storage_dir: Path = ROOT_DIR / "storage" / "images"
    max_image_size_bytes: int = 15 * 1024 * 1024
    max_image_pixels: int = 40_000_000

    # Background Worker Configuration
    worker_poll_interval: float = 2.0
    worker_lease_seconds: int = 120
    worker_heartbeat_interval: int = 40
    worker_max_concurrent_jobs: int = 1

    # Vector Database Configuration
    qdrant_storage_dir: Path = ROOT_DIR / "storage" / "qdrant"
    qdrant_face_collection: str = "snapsearch_face_embeddings"
    face_embedding_dimension: int = 512
    face_embedding_model: str = "Facenet512"

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )



settings = Settings()