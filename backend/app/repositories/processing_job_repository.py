from datetime import datetime, timedelta, timezone
from uuid import uuid4

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING, ReturnDocument
from pymongo.collection import Collection

from backend.app.db.mongo import get_database
from backend.app.models.processing_job import ProcessingJobDocument


class ProcessingJobRepository:

    def __init__(self, collection: Collection | None = None):
        self.collection = (
            collection
            if collection is not None
            else get_database()["processing_jobs"]
        )

    def create_job(self, job: ProcessingJobDocument) -> ObjectId:
        result = self.collection.insert_one(
            job.model_dump(by_alias=True)
        )
        return result.inserted_id

    def find_by_id(self, job_id: ObjectId) -> dict | None:
        return self.collection.find_one({"_id": job_id})

    def claim_next_job(
        self,
        worker_id: str,
        lease_seconds: int = 120,
        now: datetime | None = None,
        job_types: list[str] | None = None,
    ) -> dict | None:
        if not worker_id or not worker_id.strip():
            raise ValueError("worker_id cannot be empty.")

        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be greater than zero.")

        if job_types is not None:
            if not job_types or any(
                not isinstance(job_type, str) or not job_type.strip()
                for job_type in job_types
            ):
                raise ValueError("job_types must contain non-empty strings.")

            job_types = list(dict.fromkeys(job_types))

        now = now or datetime.now(timezone.utc)

        conditions = [
            {
                "$expr": {
                    "$lt": ["$attempts", "$max_attempts"]
                }
            },
            {
                "$or": [
                    {
                        "status": "pending",
                        "available_at": {"$lte": now},
                    },
                    {
                        "status": "processing",
                        "lease_expires_at": {"$lte": now},
                    },
                ]
            },
        ]

        if job_types is not None:
            conditions.append({"job_type": {"$in": job_types}})

        return self.collection.find_one_and_update(
            {"$and": conditions},
            {
                "$set": {
                    "status": "processing",
                    "locked_by": worker_id,
                    "lease_token": uuid4().hex,
                    "lease_expires_at": now + timedelta(
                        seconds=lease_seconds
                    ),
                    "updated_at": now,
                },
                "$inc": {"attempts": 1},
            },
            sort=[
                ("priority", DESCENDING),
                ("available_at", ASCENDING),
                ("created_at", ASCENDING),
            ],
            return_document=ReturnDocument.AFTER,
        )
   

    def renew_lease(
        self,
        job_id: ObjectId,
        worker_id: str,
        lease_token: str,
        lease_seconds: int = 120,
        now: datetime | None = None,
    ) -> bool:
        if not worker_id or not worker_id.strip():
            raise ValueError("worker_id cannot be empty.")

        if not lease_token:
            raise ValueError("lease_token cannot be empty.")

        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be greater than zero.")

        now = now or datetime.now(timezone.utc)

        result = self.collection.update_one(
            {
                "_id": job_id,
                "status": "processing",
                "locked_by": worker_id,
                "lease_token": lease_token,
                "lease_expires_at": {"$gt": now},
            },
            {
                "$set": {
                    "lease_expires_at": now + timedelta(
                        seconds=lease_seconds
                    ),
                    "updated_at": now,
                }
            },
        )

        return result.modified_count == 1
   
   
   
    def complete_job(
        self,
        job_id: ObjectId,
        lease_token: str,
        now: datetime | None = None,
    ) -> bool:
        now = now or datetime.now(timezone.utc)

        result = self.collection.update_one(
            {
                "_id": job_id,
                "status": "processing",
                "lease_token": lease_token,
                "lease_expires_at": {"$gt": now},
            },
            {
                "$set": {
                    "status": "completed",
                    "updated_at": now,
                },
                "$unset": {
                    "locked_by": "",
                    "lease_token": "",
                    "lease_expires_at": "",
                },
            },
        )

        return result.modified_count == 1

    def fail_job(
        self,
        job_id: ObjectId,
        lease_token: str,
        error: str,
        base_retry_seconds: int = 5,
        max_retry_seconds: int = 300,
        now: datetime | None = None,
    ) -> bool:
        if base_retry_seconds <= 0 or max_retry_seconds <= 0:
            raise ValueError("Retry delays must be positive.")

        now = now or datetime.now(timezone.utc)

        active_lease = {
            "_id": job_id,
            "status": "processing",
            "lease_token": lease_token,
            "lease_expires_at": {"$gt": now},
        }

        job = self.collection.find_one(active_lease)

        if job is None:
            return False

        attempts = job["attempts"]
        max_attempts = job["max_attempts"]

        if attempts >= max_attempts:
            new_status = "failed"
            available_at = job["available_at"]
        else:
            new_status = "pending"
            delay = min(
                base_retry_seconds * (2 ** (attempts - 1)),
                max_retry_seconds,
            )
            available_at = now + timedelta(seconds=delay)

        result = self.collection.update_one(
            active_lease,
            {
                "$set": {
                    "status": new_status,
                    "available_at": available_at,
                    "last_error": error[:2000],
                    "updated_at": now,
                },
                "$unset": {
                    "locked_by": "",
                    "lease_token": "",
                    "lease_expires_at": "",
                },
            },
        )

        return result.modified_count == 1

    def recover_expired_jobs(
        self,
        now: datetime | None = None,
    ) -> int:
        now = now or datetime.now(timezone.utc)

        result = self.collection.update_many(
            {
                "status": "processing",
                "lease_expires_at": {"$lte": now},
                "$expr": {
                    "$gte": ["$attempts", "$max_attempts"]
                },
            },
            {
                "$set": {
                    "status": "failed",
                    "last_error": (
                        "Worker lease expired; retry limit exhausted."
                    ),
                    "updated_at": now,
                },
                "$unset": {
                    "locked_by": "",
                    "lease_token": "",
                    "lease_expires_at": "",
                },
            },
        )

        return result.modified_count
   
    def delete_by_image_and_type(
        self,
        image_id: ObjectId,
        job_type: str,
    ) -> bool:
        result = self.collection.delete_one(
            {
                "image_id": image_id,
                "job_type": job_type,
                "status": "pending",
            }
        )
        return result.deleted_count == 1