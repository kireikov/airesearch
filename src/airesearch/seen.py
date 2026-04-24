"""Tiny persistence layer for article-URL deduplication across runs."""
from __future__ import annotations

import json
from pathlib import Path


class SeenStore:
    def __init__(self, path: Path):
        self.path = path
        self._seen: set[str] = set()
        if path.exists():
            try:
                self._seen = set(json.loads(path.read_text()))
            except json.JSONDecodeError:
                self._seen = set()

    def contains(self, key: str) -> bool:
        return key in self._seen

    def add(self, key: str) -> None:
        self._seen.add(key)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(sorted(self._seen), indent=0))
