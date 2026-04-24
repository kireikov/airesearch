from datetime import date, datetime, timezone

from airesearch.config import Settings, Topic
from airesearch.digest import ScoredArticle, compose_digest
from airesearch.scorer import ScoreResult
from airesearch.sources.base import Article


def _scored(title: str, score: int, topic: str) -> ScoredArticle:
    return ScoredArticle(
        article=Article(
            source_name="TestSrc",
            title=title,
            url=f"https://example.com/{title.replace(' ', '-')}",
            published=datetime(2026, 4, 24, tzinfo=timezone.utc),
            excerpt="A short excerpt describing this article.",
        ),
        score=ScoreResult(score=score, primary_topic=topic, one_line_why="relevant"),
    )


def test_compose_digest_buckets_by_score():
    topics = [Topic(name="ai-agents")]
    settings = Settings(top_n=10, bucket_high=80, bucket_medium=60)
    scored = [
        _scored("Big hit", 92, "ai-agents"),
        _scored("Mid", 70, "ai-agents"),
        _scored("Low", 30, "ai-agents"),
    ]
    out = compose_digest(scored, topics, settings, today=date(2026, 4, 24), total_reviewed=3)
    assert "Research Digest — 2026-04-24" in out
    assert "3 of 3 articles" in out
    assert "Big hit" in out
    assert "Mid" in out
    assert "Low" in out
    # High bucket header precedes mid bucket
    assert out.index("High relevance") < out.index("Worth a look")


def test_compose_digest_respects_top_n():
    topics = [Topic(name="ai-agents")]
    settings = Settings(top_n=2, bucket_high=80, bucket_medium=60)
    scored = [
        _scored("Alpha", 95, "ai-agents"),
        _scored("Bravo", 85, "ai-agents"),
        _scored("Charlie", 70, "ai-agents"),
    ]
    out = compose_digest(scored, topics, settings, today=date(2026, 4, 24), total_reviewed=3)
    assert "Alpha" in out and "Bravo" in out
    assert "Charlie" not in out
