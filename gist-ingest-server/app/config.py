from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    wiki_root: Path
    ingest_token: str
    ingest_host: str = "0.0.0.0"
    ingest_port: int = 8765


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    wiki_root_raw = os.getenv("WIKI_ROOT", "").strip()
    ingest_token = os.getenv("INGEST_TOKEN", "").strip()
    ingest_host = os.getenv("INGEST_HOST", "0.0.0.0").strip() or "0.0.0.0"
    ingest_port = int(os.getenv("INGEST_PORT", "8765"))

    if not wiki_root_raw:
        raise RuntimeError("WIKI_ROOT is not configured")
    if not ingest_token:
        raise RuntimeError("INGEST_TOKEN is not configured")

    return Settings(
        wiki_root=Path(wiki_root_raw).expanduser().resolve(),
        ingest_token=ingest_token,
        ingest_host=ingest_host,
        ingest_port=ingest_port,
    )
