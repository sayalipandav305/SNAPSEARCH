from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient, models

from backend.app.core.config import settings


class QdrantService:
    def __init__(
        self,
        storage_path: Path | None = None,
        collection_name: str | None = None,
        vector_size: int | None = None,
    ):
        self.storage_path = storage_path or settings.qdrant_storage_dir
        self.collection_name = (
            collection_name or settings.qdrant_face_collection
        )
        self.vector_size = (
            vector_size or settings.face_embedding_dimension
        )

        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.client = QdrantClient(path=str(self.storage_path))

        self._initialize_collection()

    def _initialize_collection(self) -> None:
        if self.client.collection_exists(self.collection_name):
            return

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=models.VectorParams(
                size=self.vector_size,
                distance=models.Distance.COSINE,
            ),
        )

    def upsert_face_vector(
        self,
        vector_id: str,
        embedding: list[float],
        payload: dict[str, Any],
    ) -> None:
        if len(embedding) != self.vector_size:
            raise ValueError(
                f"Expected {self.vector_size} dimensions, "
                f"received {len(embedding)}."
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                models.PointStruct(
                    id=vector_id,
                    vector=embedding,
                    payload=payload,
                )
            ],
            wait=True,
        )

    def search_faces(
        self,
        embedding: list[float],
        limit: int = 10,
        query_filter: models.Filter | None = None,
    ) -> list[Any]:
        if len(embedding) != self.vector_size:
            raise ValueError("Invalid embedding dimensions.")

        return self.client.query_points(
            collection_name=self.collection_name,
            query=embedding,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
        ).points

    def get_face_vector(self, vector_id: str) -> list[float] | None:
        points = self.client.retrieve(
            collection_name=self.collection_name,
            ids=[vector_id],
            with_vectors=True,
        )

        if not points:
            return None

        vector = points[0].vector

        if vector is None or isinstance(vector, dict):
            raise ValueError("Invalid face vector format.")

        return [float(value) for value in vector]

    def delete_face_vector(self, vector_id: str) -> None:
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=[vector_id],
            wait=True,
        )

    def close(self) -> None:
        self.client.close()