from datetime import datetime, timezone

from airesearch.config import Settings, Topic
from airesearch.scorer import StubClient, score_article
from airesearch.sources.base import Article


def _make_article(title: str, excerpt: str) -> Article:
    return Article(
        source_name="TestSource",
        title=title,
        url="https://example.com/a",
        published=datetime(2026, 4, 24, tzinfo=timezone.utc),
        excerpt=excerpt,
    )


def test_stub_scorer_hits_topic_keywords():
    topics = [
        Topic(name="ai-agents", keywords=["agentic", "tool use"], weight=1.0),
        Topic(name="robotics", keywords=["manipulation"], weight=1.0),
    ]
    article = _make_article(
        title="A practical guide to tool use in agentic systems",
        excerpt="We explore tool use in agentic pipelines.",
    )
    settings = Settings(llm_provider="stub")
    result = score_article(article, topics, StubClient(topics), settings)
    assert result.score >= 60
    assert result.primary_topic == "ai-agents"


def test_stub_scorer_off_topic_low_score():
    topics = [Topic(name="robotics", keywords=["manipulation"], weight=1.0)]
    article = _make_article("Weekly recipes for sourdough", "Flour, water, salt.")
    settings = Settings(llm_provider="stub")
    result = score_article(article, topics, StubClient(topics), settings)
    assert result.score < 40
