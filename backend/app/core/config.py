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

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
