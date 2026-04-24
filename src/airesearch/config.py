"""Configuration loader: topics, sources, settings (three YAML files)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass


@dataclass(frozen=True)
class Topic:
    name: str
    keywords: list[str] = field(default_factory=list)
    weight: float = 1.0


@dataclass(frozen=True)
class Source:
    name: str
    kind: str  # "rss" for v0.1
    url: str
    enabled: bool = True


@dataclass(frozen=True)
class Settings:
    top_n: int = 10
    bucket_high: int = 80          # score >= this → high relevance
    bucket_medium: int = 60        # score >= this → medium
    max_articles_per_source: int = 20
    excerpt_chars: int = 1200      # chars of article text fed to scorer
    timezone: str = "Europe/Moscow"
    digest_dir: Path = Path("vault/wiki/digests")
    seen_articles_path: Path = Path("seen-articles.json")
    # LLM
    llm_provider: str = "anthropic"
    model: str = "claude-haiku-4-5"
    anthropic_api_key: str | None = None
    openai_api_key: str | None = None
    # Run behaviour
    dry_run: bool = False


def _load_yaml(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"Config file missing: {path}")
    with path.open() as fh:
        return yaml.safe_load(fh) or {}


def load_topics(path: Path) -> list[Topic]:
    data = _load_yaml(path)
    raw = data.get("topics", [])
    out: list[Topic] = []
    for item in raw:
        if isinstance(item, str):
            out.append(Topic(name=item))
        else:
            out.append(
                Topic(
                    name=item["name"],
                    keywords=item.get("keywords", []) or [],
                    weight=float(item.get("weight", 1.0)),
                )
            )
    return out


def load_sources(path: Path) -> list[Source]:
    data = _load_yaml(path)
    raw = data.get("sources", [])
    return [
        Source(
            name=s["name"],
            kind=s.get("kind", "rss"),
            url=s["url"],
            enabled=s.get("enabled", True),
        )
        for s in raw
    ]


def load_settings(path: Path | None) -> Settings:
    import os

    data = _load_yaml(path) if path and path.exists() else {}
    return Settings(
        top_n=int(data.get("top_n", 10)),
        bucket_high=int(data.get("bucket_high", 80)),
        bucket_medium=int(data.get("bucket_medium", 60)),
        max_articles_per_source=int(data.get("max_articles_per_source", 20)),
        excerpt_chars=int(data.get("excerpt_chars", 1200)),
        timezone=data.get("timezone", "Europe/Moscow"),
        digest_dir=Path(data.get("digest_dir", "vault/wiki/digests")),
        seen_articles_path=Path(data.get("seen_articles_path", "seen-articles.json")),
        llm_provider=data.get("llm_provider", "anthropic"),
        model=data.get("model", "claude-haiku-4-5"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        dry_run=bool(data.get("dry_run", False)),
    )
