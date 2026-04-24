"""Source adapter contract + the Article data class."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class Article:
    source_name: str
    title: str
    url: str
    published: datetime | None
    excerpt: str = ""  # plain-text excerpt (first N chars of article)
    author: str = ""
    tags: tuple[str, ...] = field(default_factory=tuple)

    @property
    def key(self) -> str:
        """Stable dedup key."""
        return self.url.split("?")[0].rstrip("/")


class SourceAdapter(Protocol):
    name: str

    def fetch(self, max_articles: int) -> list[Article]: ...
