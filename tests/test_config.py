from pathlib import Path

import pytest

from airesearch.config import load_sources, load_topics


def test_load_topics_from_yaml(tmp_path: Path):
    p = tmp_path / "topics.yaml"
    p.write_text(
        """
topics:
  - name: ai-agents
    keywords: [agentic, tool use]
    weight: 1.5
  - just-a-string-topic
""".strip()
    )
    topics = load_topics(p)
    assert len(topics) == 2
    assert topics[0].name == "ai-agents"
    assert topics[0].keywords == ["agentic", "tool use"]
    assert topics[0].weight == 1.5
    assert topics[1].name == "just-a-string-topic"
    assert topics[1].keywords == []
    assert topics[1].weight == 1.0


def test_load_sources_defaults(tmp_path: Path):
    p = tmp_path / "sources.yaml"
    p.write_text(
        """
sources:
  - name: X
    url: https://example.com/feed
""".strip()
    )
    sources = load_sources(p)
    assert len(sources) == 1
    assert sources[0].kind == "rss"
    assert sources[0].enabled is True


def test_load_topics_missing_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_topics(tmp_path / "nope.yaml")
