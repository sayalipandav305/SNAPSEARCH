
import asyncio
import logging
import socket
from collections.abc import Awaitable, Callable
from typing import Any

from bson import ObjectId

from backend.app.core.config import settings
from backend.app.repositories.processing_job_repository import (
    ProcessingJobRepository,
)

logger = logging.getLogger(__name__)

JobHandler = Callable[[dict[str, Any]], Awaitable[None]]


class ProcessingWorker:
    def __init__(
        self,
        worker_id: str | None = None,
        job_repository: ProcessingJobRepository | None = None,
        lease_seconds: int | None = None,
        poll_interval: float | None = None,
    ):
        self.worker_id = worker_id or (
            f"{socket.gethostname()}-{ObjectId()}"
        )

        self.job_repository = (
            job_repository or ProcessingJobRepository()
        )

        self.lease_seconds = (
            lease_seconds
            if lease_seconds is not None
            else settings.worker_lease_seconds
        )

        self.poll_interval = (
            poll_interval
            if poll_interval is not None
            else settings.worker_poll_interval
        )

        self.heartbeat_interval = settings.worker_heartbeat_interval

        if self.lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive.")

        if not 0 < self.heartbeat_interval < self.lease_seconds:
            raise ValueError(
                "worker_heartbeat_interval must be positive "
                "and less than lease_seconds."
            )

        if self.poll_interval <= 0:
            raise ValueError("poll_interval must be positive.")

        self.handlers: dict[str, JobHandler] = {}
        self._stop_event = asyncio.Event()

    def register_handler(
        self,
        job_type: str,
        handler: JobHandler,
    ) -> None:
        if not job_type.strip():
            raise ValueError("job_type cannot be empty.")

        self.handlers[job_type] = handler

    async def _heartbeat(
        self,
        job: dict[str, Any],
        stop_heartbeat: asyncio.Event,
        lease_lost: asyncio.Event,
    ) -> None:
        while not stop_heartbeat.is_set():
            try:
                await asyncio.wait_for(
                    stop_heartbeat.wait(),
                    timeout=self.heartbeat_interval,
                )
                return

            except asyncio.TimeoutError:
                pass

            try:
                renewed = self.job_repository.renew_lease(
                    job_id=job["_id"],
                    worker_id=self.worker_id,
                    lease_token=job["lease_token"],
                    lease_seconds=self.lease_seconds,
                )

            except Exception:
                logger.exception(
                    "Heartbeat failed for job %s",
                    job["_id"],
                )
                lease_lost.set()
                return

            if not renewed:
                logger.warning(
                    "Lost lease for job %s",
                    job["_id"],
                )
                lease_lost.set()
                return

    async def process_job(
        self,
        job: dict[str, Any],
    ) -> None:
        job_id = job["_id"]
        job_type = job["job_type"]
        lease_token = job["lease_token"]

        handler = self.handlers.get(job_type)

        if handler is None:
            self.job_repository.fail_job(
                job_id,
                lease_token,
                f"Unsupported job type: {job_type}",
            )

            logger.error(
                "Unsupported job type: %s",
                job_type,
            )
            return

        stop_heartbeat = asyncio.Event()
        lease_lost = asyncio.Event()

        heartbeat_task = asyncio.create_task(
            self._heartbeat(
                job,
                stop_heartbeat,
                lease_lost,
            )
        )

        handler_task = asyncio.create_task(handler(job))

        try:
            done, _ = await asyncio.wait(
                {handler_task, heartbeat_task},
                return_when=asyncio.FIRST_COMPLETED,
            )

            # The lease was lost while the handler was running.
            if heartbeat_task in done and lease_lost.is_set():
                logger.warning(
                    "Cancelling handler for job %s because "
                    "its lease was lost.",
                    job_id,
                )

                handler_task.cancel()

                await asyncio.gather(
                    handler_task,
                    return_exceptions=True,
                )
                return

            # Propagate handler errors to the exception handler below.
            await handler_task

            if lease_lost.is_set():
                logger.warning(
                    "Skipping completion for job %s: lease lost.",
                    job_id,
                )
                return

            completed = self.job_repository.complete_job(
                job_id,
                lease_token,
            )

            if not completed:
                logger.warning(
                    "Could not complete job %s: lease lost or expired.",
                    job_id,
                )

        except asyncio.CancelledError:
            logger.info(
                "Processing of job %s was cancelled.",
                job_id,
            )
            raise

        except Exception as exc:
            logger.exception(
                "Job %s failed.",
                job_id,
            )

            if not lease_lost.is_set():
                self.job_repository.fail_job(
                    job_id,
                    lease_token,
                    str(exc),
                )

        finally:
            stop_heartbeat.set()

            if not handler_task.done():
                handler_task.cancel()

            await asyncio.gather(
                handler_task,
                heartbeat_task,
                return_exceptions=True,
            )

    async def run_once(self) -> bool:
        if not self.handlers:
            return False

        job = self.job_repository.claim_next_job(
            worker_id=self.worker_id,
            lease_seconds=self.lease_seconds,
            job_types=list(self.handlers.keys()),
        )

        if job is None:
            return False

        await self.process_job(job)
        return True

    async def run(self) -> None:
        logger.info(
            "Worker %s started.",
            self.worker_id,
        )

        while not self._stop_event.is_set():
            processed = await self.run_once()

            if not processed:
                try:
                    await asyncio.wait_for(
                        self._stop_event.wait(),
                        timeout=self.poll_interval,
                    )

                except asyncio.TimeoutError:
                    pass

        logger.info(
            "Worker %s stopped.",
            self.worker_id,
        )

    def stop(self) -> None:
        self._stop_event.set()
