from __future__ import annotations

from urllib.parse import urlparse

import httpx

from .models import GitHubReadmeResult


README_CANDIDATES = (
    "README.md",
    "README.MD",
    "readme.md",
    "README.txt",
)


def _extract_repo(source_url: str) -> tuple[str, str] | None:
    parsed = urlparse(source_url)
    if parsed.netloc.lower() not in {"github.com", "www.github.com"}:
        return None
    segments = [segment for segment in parsed.path.split("/") if segment]
    if len(segments) < 2:
        return None
    owner, repo = segments[0], segments[1]
    if repo.endswith(".git"):
        repo = repo[:-4]
    if not owner or not repo:
        return None
    return owner, repo


def fetch_github_readme(source_url: str) -> GitHubReadmeResult:
    repo_parts = _extract_repo(source_url)
    if repo_parts is None:
        return GitHubReadmeResult(fetched=False, error="URL is not a GitHub repository URL")

    owner, repo = repo_parts
    headers = {
        "Accept": "application/vnd.github.raw+json",
        "User-Agent": "gist-ingest-server/1.0",
    }
    api_url = f"https://api.github.com/repos/{owner}/{repo}/readme"

    try:
        with httpx.Client(timeout=12.0, follow_redirects=True, headers=headers) as client:
            response = client.get(api_url)
            if response.status_code >= 400:
                return GitHubReadmeResult(
                    repo=f"{owner}/{repo}",
                    source_url=source_url,
                    fetched=False,
                    error=f"GitHub README request failed with HTTP {response.status_code}",
                )

            content = response.text.strip()
            excerpt = content[:4000] if content else None
            return GitHubReadmeResult(
                repo=f"{owner}/{repo}",
                source_url=source_url,
                readme_url=api_url,
                excerpt=excerpt,
                fetched=bool(excerpt),
            )
    except Exception as exc:
        return GitHubReadmeResult(
            repo=f"{owner}/{repo}",
            source_url=source_url,
            fetched=False,
            error=str(exc),
        )
