"""Generic RSS / Atom adapter using feedparser."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from html import unescape

from .base import Article


_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def _strip_html(s: str) -> str:
    return _WS_RE.sub(" ", unescape(_TAG_RE.sub(" ", s or ""))).strip()


DEFAULT_USER_AGENT = "Mozilla/5.0 (compatible; airesearch/0.1; +https://github.com/kireikov/airesearch)"


class RSSAdapter:
    def __init__(self, name: str, url: str, user_agent: str = DEFAULT_USER_AGENT, timeout: int = 20):
        self.name = name
        self.url = url
        self.user_agent = user_agent
        self.timeout = timeout

    def fetch(self, max_articles: int = 20) -> list[Article]:
        import feedparser  # lazy import
        import requests

        # Use requests with an explicit UA — many feeds 403 empty responses
        # without one, and feedparser's built-in fetcher sometimes hits SSL
        # issues on stock Python installs.
        resp = requests.get(
            self.url,
            headers={"User-Agent": self.user_agent, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        parsed = feedparser.parse(resp.content)
        articles: list[Article] = []
        for entry in parsed.entries[:max_articles]:
            title = _strip_html(entry.get("title", "(untitled)"))
            url = entry.get("link") or entry.get("id") or ""
            if not url:
                continue
            published = self._parse_date(entry)
            excerpt = self._extract_excerpt(entry)
            author = entry.get("author", "")
            tags = tuple(t.get("term", "") for t in entry.get("tags", []) if t.get("term"))
            articles.append(
                Article(
                    source_name=self.name,
                    title=title,
                    url=url,
                    published=published,
                    excerpt=excerpt,
                    author=author,
                    tags=tags,
                )
            )
        return articles

    @staticmethod
    def _parse_date(entry) -> datetime | None:
        for key in ("published_parsed", "updated_parsed"):
            val = entry.get(key)
            if val:
                try:
                    return datetime(*val[:6], tzinfo=timezone.utc)
                except (TypeError, ValueError):
                    continue
        return None

    @staticmethod
    def _extract_excerpt(entry) -> str:
        for key in ("summary", "description"):
            val = entry.get(key)
            if val:
                return _strip_html(val)
        content = entry.get("content")
        if content and isinstance(content, list):
            return _strip_html(content[0].get("value", ""))
        return ""
