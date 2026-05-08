from __future__ import annotations

import json
import re
from datetime import timezone
from pathlib import Path

from .models import GitHubReadmeResult, IngestRequest, WriteResult


def slugify(value: str) -> str:
    normalized = value.strip().lower()
    normalized = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", normalized)
    normalized = normalized.strip("-")
    return normalized or "unassigned"


def _ensure_markdown_file(path: Path, title: str) -> None:
    if not path.exists():
        path.write_text(f"# {title}\n\n", encoding="utf-8")


def _append_text(path: Path, text: str, title: str) -> None:
    _ensure_markdown_file(path, title)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(text)


class WikiWriter:
    def __init__(self, wiki_root: Path) -> None:
        self.wiki_root = wiki_root

    def write(
        self,
        request: IngestRequest,
        job_id: str,
        github_readme: GitHubReadmeResult | None = None,
    ) -> WriteResult:
        project_name = request.project or "unassigned"
        project_slug = slugify(project_name)
        raw_dir = self.wiki_root / "RAW" / project_slug
        project_dir = self.wiki_root / "Wiki" / "projects" / project_slug
        raw_dir.mkdir(parents=True, exist_ok=True)
        project_dir.mkdir(parents=True, exist_ok=True)

        timestamp = request.triggered_at.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        raw_file = raw_dir / f"{timestamp}-{slugify(request.title)}-{job_id}.json"

        payload = request.model_dump(mode="json")
        payload["job_id"] = job_id
        payload["github_readme"] = github_readme.model_dump(mode="json") if github_readme else None
        raw_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        sources_path = project_dir / "sources.md"
        github_path = project_dir / "github.md"
        insights_path = project_dir / "insights.md"
        ingest_log_path = project_dir / "ingest_log.md"

        markdown_targets = [str(sources_path), str(github_path), str(insights_path), str(ingest_log_path)]
        source_type = request.source_type.strip().lower()
        target_path = self._pick_target_path(source_type, request.source_url, sources_path, github_path, insights_path)

        entry = self._build_entry(request, job_id, raw_file, github_readme)
        _append_text(target_path, entry, self._title_for_path(target_path))
        _append_text(
            ingest_log_path,
            self._build_ingest_log(request, job_id, raw_file, target_path),
            "Ingest Log",
        )

        return WriteResult(
            raw_file=str(raw_file),
            project_dir=str(project_dir),
            markdown_targets=markdown_targets,
            github_readme=github_readme,
        )

    def _pick_target_path(
        self,
        source_type: str,
        source_url: str | None,
        sources_path: Path,
        github_path: Path,
        insights_path: Path,
    ) -> Path:
        normalized_url = (source_url or "").lower()
        if source_type == "github" or "github.com/" in normalized_url:
            return github_path
        if source_type == "insight":
            return insights_path
        return sources_path

    def _title_for_path(self, path: Path) -> str:
        if path.name == "github.md":
            return "GitHub Sources"
        if path.name == "insights.md":
            return "Insights"
        if path.name == "ingest_log.md":
            return "Ingest Log"
        return "Sources"

    def _build_entry(
        self,
        request: IngestRequest,
        job_id: str,
        raw_file: Path,
        github_readme: GitHubReadmeResult | None,
    ) -> str:
        timestamp = request.triggered_at.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        lines = [
            f"## {request.title}",
            "",
            f"- Synced At: {timestamp}",
            f"- Job ID: `{job_id}`",
            f"- Item ID: `{request.item_id}`",
            f"- Item Type: `{request.item_type}`",
            f"- Source Type: `{request.source_type}`",
            f"- RAW: `{raw_file}`",
        ]
        if request.source_url:
            lines.append(f"- Source URL: {request.source_url}")
        if request.audio_url:
            lines.append(f"- Audio URL: {request.audio_url}")
        lines.extend(["", "### Summary", "", request.summary or "_No summary_", ""])

        content_markdown = (request.content_markdown or "").strip()
        if content_markdown:
            lines.extend(["### Content", "", content_markdown, ""])

        if request.note:
            lines.extend(["### Note", "", request.note, ""])

        if request.meta_json:
            lines.extend(
                [
                    "### Meta JSON",
                    "",
                    "```json",
                    json.dumps(request.meta_json, ensure_ascii=False, indent=2),
                    "```",
                    "",
                ]
            )

        if github_readme and github_readme.fetched and github_readme.excerpt:
            lines.extend(
                [
                    "### README Excerpt",
                    "",
                    github_readme.excerpt,
                    "",
                ]
            )
        elif github_readme and github_readme.error:
            lines.extend(
                [
                    "### README Fetch",
                    "",
                    f"Failed to fetch README: {github_readme.error}",
                    "",
                ]
            )

        return "\n".join(lines) + "\n"

    def _build_ingest_log(
        self,
        request: IngestRequest,
        job_id: str,
        raw_file: Path,
        target_path: Path,
    ) -> str:
        timestamp = request.triggered_at.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        return (
            f"- [{timestamp}] `{job_id}` {request.title} "
            f"(item=`{request.item_id}`, sourceType=`{request.source_type}`) "
            f"-> `{target_path.name}` raw=`{raw_file.name}`\n"
        )
