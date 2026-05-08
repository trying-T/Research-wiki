from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class IngestRequest(BaseModel):
    item_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    source_type: str = Field(min_length=1)
    item_type: str = Field(min_length=1)
    project: str | None = None
    summary: str = ""
    content_markdown: str = ""
    note: str | None = None
    source_url: str | None = None
    audio_url: str | None = None
    meta_json: dict[str, Any] | None = None
    created_at: datetime | None = None
    triggered_at: datetime = Field(default_factory=utc_now)


class GitHubReadmeResult(BaseModel):
    repo: str | None = None
    branch: str | None = None
    source_url: str | None = None
    readme_url: str | None = None
    excerpt: str | None = None
    fetched: bool = False
    error: str | None = None


class WriteResult(BaseModel):
    raw_file: str
    project_dir: str
    markdown_targets: list[str]
    github_readme: GitHubReadmeResult | None = None


class JobRecord(BaseModel):
    job_id: str = Field(default_factory=lambda: str(uuid4()))
    status: Literal["running", "completed", "failed"] = "running"
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    request: IngestRequest
    result: WriteResult | None = None
    error: str | None = None


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    wiki_root: str
    jobs_in_memory: int


class IngestAcceptedResponse(BaseModel):
    job_id: str
    status: Literal["running", "completed", "failed"]
    project: str
    markdown_targets: list[str] = Field(default_factory=list)
    raw_file: str | None = None
    error: str | None = None


class JobResponse(BaseModel):
    job_id: str
    status: Literal["running", "completed", "failed"]
    project: str
    markdown_targets: list[str] = Field(default_factory=list)
    raw_file: str | None = None
    github_readme: GitHubReadmeResult | None = None
    error: str | None = None
    updated_at: datetime
