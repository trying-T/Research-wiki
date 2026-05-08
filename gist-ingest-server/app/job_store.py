from __future__ import annotations

from datetime import datetime, timezone
from threading import Lock

from .models import JobRecord, WriteResult


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class JobStore:
    def __init__(self) -> None:
        self._jobs: dict[str, JobRecord] = {}
        self._lock = Lock()

    def create(self, job: JobRecord) -> JobRecord:
        with self._lock:
            self._jobs[job.job_id] = job
            return job

    def mark_completed(self, job_id: str, result: WriteResult) -> JobRecord:
        with self._lock:
            job = self._jobs[job_id]
            updated = job.model_copy(
                update={
                    "status": "completed",
                    "result": result,
                    "updated_at": utc_now(),
                    "error": None,
                }
            )
            self._jobs[job_id] = updated
            return updated

    def mark_failed(self, job_id: str, error: str) -> JobRecord:
        with self._lock:
            job = self._jobs[job_id]
            updated = job.model_copy(
                update={
                    "status": "failed",
                    "updated_at": utc_now(),
                    "error": error,
                }
            )
            self._jobs[job_id] = updated
            return updated

    def get(self, job_id: str) -> JobRecord | None:
        with self._lock:
            return self._jobs.get(job_id)

    def count(self) -> int:
        with self._lock:
            return len(self._jobs)
