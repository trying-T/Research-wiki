from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, status

from .auth import require_bearer_token
from .config import Settings, get_settings
from .github_reader import fetch_github_readme
from .job_store import JobStore
from .models import (
    HealthResponse,
    IngestAcceptedResponse,
    IngestRequest,
    JobRecord,
    JobResponse,
)
from .wiki_writer import WikiWriter


app = FastAPI(title="gist-ingest-server", version="0.1.0")
job_store = JobStore()


@app.get("/api/v1/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    settings.wiki_root.mkdir(parents=True, exist_ok=True)
    return HealthResponse(
        wiki_root=str(settings.wiki_root),
        jobs_in_memory=job_store.count(),
    )


@app.post(
    "/api/v1/ingest",
    response_model=IngestAcceptedResponse,
    dependencies=[Depends(require_bearer_token)],
)
def ingest(
    request: IngestRequest,
    settings: Settings = Depends(get_settings),
) -> IngestAcceptedResponse:
    job = job_store.create(JobRecord(request=request))
    writer = WikiWriter(settings.wiki_root)

    try:
        github_readme = None
        source_url = (request.source_url or "").lower()
        if request.source_type.lower() == "github" or "github.com/" in source_url:
            github_readme = fetch_github_readme(request.source_url or "")

        result = writer.write(request=request, job_id=job.job_id, github_readme=github_readme)
        completed = job_store.mark_completed(job.job_id, result)
        return IngestAcceptedResponse(
            job_id=completed.job_id,
            status=completed.status,
            project=request.project or "unassigned",
            markdown_targets=result.markdown_targets,
            raw_file=result.raw_file,
        )
    except Exception as exc:
        failed = job_store.mark_failed(job.job_id, str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "job_id": failed.job_id,
                "status": failed.status,
                "error": failed.error,
            },
        ) from exc


@app.get(
    "/api/v1/jobs/{job_id}",
    response_model=JobResponse,
    dependencies=[Depends(require_bearer_token)],
)
def get_job(job_id: str) -> JobResponse:
    job = job_store.get(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    return JobResponse(
        job_id=job.job_id,
        status=job.status,
        project=job.request.project or "unassigned",
        markdown_targets=job.result.markdown_targets if job.result else [],
        raw_file=job.result.raw_file if job.result else None,
        github_readme=job.result.github_readme if job.result else None,
        error=job.error,
        updated_at=job.updated_at,
    )
