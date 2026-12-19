from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from backend.app.db.mongo import get_database
from backend.app.models.processing_job import ProcessingJobDocument
from backend.app.repositories.processing_job_repository import (
    ProcessingJobRepository,
)


@pytest.fixture
def repository():
    collection_name = f"processing_jobs_test_{uuid4().hex}"
    collection = get_database()[collection_name]

    collection.create_index(
        [("image_id", 1), ("job_type", 1)],
        unique=True,
    )

    yield ProcessingJobRepository(collection)

    collection.drop()


def make_job(
    max_attempts=3,
    priority=0,
):
    return ProcessingJobDocument(
        image_id=ObjectId(),
        job_type="face_detection",
        max_attempts=max_attempts,
        priority=priority,
    )


def test_create_and_find_job(repository):
    job = make_job()
    job_id = repository.create_job(job)

    saved = repository.find_by_id(job_id)

    assert saved is not None
    assert saved["image_id"] == job.image_id
    assert saved["status"] == "pending"
    assert saved["attempts"] == 0


def test_duplicate_image_job_type_is_rejected(repository):
    job = make_job()

    repository.create_job(job)

    duplicate = ProcessingJobDocument(
        image_id=job.image_id,
        job_type=job.job_type,
    )

    with pytest.raises(DuplicateKeyError):
        repository.create_job(duplicate)


def test_claim_job_increments_attempts(repository):
    job_id = repository.create_job(make_job())
    now = datetime.now(timezone.utc)

    claimed = repository.claim_next_job(
        "worker-1",
        lease_seconds=60,
        now=now,
    )

    assert claimed is not None
    assert claimed["_id"] == job_id
    assert claimed["status"] == "processing"
    assert claimed["attempts"] == 1
    assert claimed["locked_by"] == "worker-1"
    assert claimed["lease_token"]


def test_only_one_worker_can_claim_one_job(repository):
    repository.create_job(make_job())

    now = datetime.now(timezone.utc)

    def claim(worker_id):
        return repository.claim_next_job(
            worker_id,
            now=now,
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(claim, ["worker-1", "worker-2"])
        )

    successful_claims = [
        result for result in results if result is not None
    ]

    assert len(successful_claims) == 1


def test_successful_completion(repository):
    job_id = repository.create_job(make_job())
    now = datetime.now(timezone.utc)

    claimed = repository.claim_next_job(
        "worker-1",
        now=now,
    )

    assert repository.complete_job(
        job_id,
        claimed["lease_token"],
        now=now + timedelta(seconds=1),
    )

    saved = repository.find_by_id(job_id)

    assert saved["status"] == "completed"
    assert saved.get("lease_token") is None


def test_stale_worker_cannot_complete_job(repository):
    job_id = repository.create_job(make_job())
    now = datetime.now(timezone.utc)

    claimed = repository.claim_next_job(
        "worker-1",
        lease_seconds=5,
        now=now,
    )

    expired_time = now + timedelta(seconds=6)

    assert not repository.complete_job(
        job_id,
        claimed["lease_token"],
        now=expired_time,
    )


def test_expired_job_can_be_reclaimed(repository):
    job_id = repository.create_job(
        make_job(max_attempts=3)
    )

    now = datetime.now(timezone.utc)

    first = repository.claim_next_job(
        "worker-1",
        lease_seconds=5,
        now=now,
    )

    second = repository.claim_next_job(
        "worker-2",
        lease_seconds=30,
        now=now + timedelta(seconds=6),
    )

    assert second is not None
    assert second["_id"] == job_id
    assert second["attempts"] == 2
    assert second["lease_token"] != first["lease_token"]


def test_retry_uses_exponential_backoff(repository):
    job_id = repository.create_job(make_job())
    now = datetime.now(timezone.utc)

    claimed = repository.claim_next_job(
        "worker-1",
        now=now,
    )

    assert repository.fail_job(
        job_id,
        claimed["lease_token"],
        "Temporary failure",
        base_retry_seconds=5,
        now=now + timedelta(seconds=1),
    )

    saved = repository.find_by_id(job_id)

    assert saved["status"] == "pending"
    assert saved["attempts"] == 1
    assert saved["last_error"] == "Temporary failure"


def test_retry_limit_marks_job_failed(repository):
    job_id = repository.create_job(
        make_job(max_attempts=1)
    )

    now = datetime.now(timezone.utc)

    claimed = repository.claim_next_job(
        "worker-1",
        now=now,
    )

    assert repository.fail_job(
        job_id,
        claimed["lease_token"],
        "Permanent failure",
        now=now + timedelta(seconds=1),
    )

    saved = repository.find_by_id(job_id)

    assert saved["status"] == "failed"


def test_expired_job_with_exhausted_attempts_is_recovered(repository):
    job_id = repository.create_job(
        make_job(max_attempts=1)
    )

    now = datetime.now(timezone.utc)

    repository.claim_next_job(
        "worker-1",
        lease_seconds=5,
        now=now,
    )

    recovered = repository.recover_expired_jobs(
        now=now + timedelta(seconds=6)
    )

    assert recovered == 1

    saved = repository.find_by_id(job_id)

    assert saved["status"] == "failed"
    assert saved["last_error"]


def test_worker_claims_only_supported_job_types(repository):
    face_job = make_job()

    semantic_job = ProcessingJobDocument(
        image_id=ObjectId(),
        job_type="semantic_search",
    )

    repository.create_job(face_job)
    semantic_job_id = repository.create_job(semantic_job)

    claimed = repository.claim_next_job(
        "face-worker",
        job_types=["face_detection"],
    )

    assert claimed is not None
    assert claimed["job_type"] == "face_detection"

    untouched = repository.find_by_id(semantic_job_id)
    assert untouched["status"] == "pending"


def test_worker_does_not_claim_unsupported_job_type(repository):
    semantic_job = ProcessingJobDocument(
        image_id=ObjectId(),
        job_type="semantic_search",
    )
    semantic_job_id = repository.create_job(semantic_job)

    claimed = repository.claim_next_job(
        "face-worker",
        job_types=["face_detection"],
    )

    assert claimed is None
    assert repository.find_by_id(semantic_job_id)["status"] == "pending"


def test_empty_job_types_are_rejected(repository):
    with pytest.raises(ValueError):
        repository.claim_next_job(
            "face-worker",
            job_types=[],
        )


def test_blank_job_type_is_rejected(repository):
    with pytest.raises(ValueError):
        repository.claim_next_job(
            "face-worker",
            job_types=["face_detection", " "],
        )
