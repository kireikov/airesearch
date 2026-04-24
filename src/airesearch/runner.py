"""Orchestrator: fetch → dedup → score → digest → persist."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .config import Settings, Source, Topic, load_settings, load_sources, load_topics
from .digest import ScoredArticle, compose_digest, write_digest
from .scorer import LLMClient, make_client, score_article
from .seen import SeenStore
from .sources import RSSAdapter
from .sources.base import Article


@dataclass(frozen=True)
class RunInputs:
    topics: list[Topic]
    sources: list[Source]
    settings: Settings


def build_adapters(sources: list[Source]):
    adapters = []
    for s in sources:
        if not s.enabled:
            continue
        if s.kind == "rss":
            adapters.append(RSSAdapter(s.name, s.url))
        else:
            print(f"[warn] Unknown source kind for {s.name}: {s.kind} — skipping")
    return adapters


def fetch_all(adapters, max_per_source: int) -> list[Article]:
    articles: list[Article] = []
    for adapter in adapters:
        try:
            got = adapter.fetch(max_articles=max_per_source)
            print(f"[fetch] {adapter.name}: {len(got)}")
            articles.extend(got)
        except Exception as exc:
            print(f"[fetch] {adapter.name}: ERROR {exc}")
    return articles


def run(
    topics_path: Path,
    sources_path: Path,
    settings_path: Path | None,
    dry_run: bool = False,
    today: date | None = None,
) -> Path | None:
    topics = load_topics(topics_path)
    sources = load_sources(sources_path)
    settings = load_settings(settings_path)
    if dry_run:
        settings = _override_dry_run(settings)

    print(
        f"Topics: {[t.name for t in topics]}"
        f"  |  Sources: {[s.name for s in sources if s.enabled]}"
    )

    seen = SeenStore(settings.seen_articles_path)
    adapters = build_adapters(sources)
    raw_articles = fetch_all(adapters, settings.max_articles_per_source)

    fresh = [a for a in raw_articles if not seen.contains(a.key)]
    print(f"Fresh (not yet scored): {len(fresh)}/{len(raw_articles)}")

    if not fresh:
        print("Nothing new today. Exiting.")
        return None

    client: LLMClient = make_client(settings, topics)

    scored: list[ScoredArticle] = []
    for article in fresh:
        result = score_article(article, topics, client, settings)
        scored.append(ScoredArticle(article=article, score=result))
        seen.add(article.key)

    content = compose_digest(
        scored, topics, settings, today=today, total_reviewed=len(fresh)
    )
    digest_path = write_digest(content, settings.digest_dir, today=today)
    seen.save()
    print(f"Digest written: {digest_path}")
    return digest_path


def _override_dry_run(settings: Settings) -> Settings:
    from dataclasses import replace

    return replace(settings, llm_provider="stub", dry_run=True)
