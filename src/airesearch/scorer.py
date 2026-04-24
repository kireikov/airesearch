"""LLM-based relevance scorer.

Input: one Article + the user's topic list.
Output: ScoreResult with integer score, primary topic, and a one-liner.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Protocol

from .config import Settings, Topic
from .sources.base import Article


SCORING_SYSTEM = """You rate how relevant an article is to a researcher's current topics.

Output JSON only. No prose, no code fences.
Schema:
{
  "score": <integer 0-100>,
  "primary_topic": "<the topic name it best matches, or null>",
  "one_line_why": "<<=15 words>"
}

Scoring rubric:
- 90+: near-perfect topical match with substantive new content
- 70-89: clearly on-topic; incremental or adjacent
- 40-69: tangential; maybe useful context
- <40: off-topic

No hedging. Pick a number and own it."""


@dataclass(frozen=True)
class ScoreResult:
    score: int
    primary_topic: str | None
    one_line_why: str


class LLMClient(Protocol):
    def complete_json(self, system: str, user: str) -> dict: ...


def _build_user_prompt(article: Article, topics: list[Topic], excerpt_chars: int) -> str:
    topic_lines = []
    for t in topics:
        kw = f" (keywords: {', '.join(t.keywords)})" if t.keywords else ""
        w = f" [weight {t.weight}]" if t.weight != 1.0 else ""
        topic_lines.append(f"- {t.name}{kw}{w}")
    topics_block = "\n".join(topic_lines) if topic_lines else "(none)"

    excerpt = (article.excerpt or "")[:excerpt_chars]
    published = article.published.date().isoformat() if article.published else "unknown"

    return (
        f"Researcher topics:\n{topics_block}\n\n"
        f"Article:\n"
        f"- Title: {article.title}\n"
        f"- Source: {article.source_name}\n"
        f"- Published: {published}\n"
        f"- Excerpt: {excerpt}\n"
    )


class AnthropicClient:
    def __init__(self, api_key: str, model: str = "claude-haiku-4-5"):
        self.api_key = api_key
        self.model = model

    def complete_json(self, system: str, user: str) -> dict:
        from anthropic import Anthropic

        client = Anthropic(api_key=self.api_key)
        resp = client.messages.create(
            model=self.model,
            system=system,
            messages=[{"role": "user", "content": user}],
            max_tokens=400,
            temperature=0,
        )
        text = resp.content[0].text.strip()
        return _parse_json_loose(text)


class OpenAIClient:
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.model = model

    def complete_json(self, system: str, user: str) -> dict:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
        resp = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format={"type": "json_object"},
            max_tokens=400,
            temperature=0,
        )
        return json.loads(resp.choices[0].message.content)


class StubClient:
    """Deterministic offline client: scores articles by simple keyword hits.

    Useful in tests and --dry-run without network. Matches only against the
    Title + Source + Excerpt section of the user prompt so the topic list
    echoing at the top of the prompt does not cause false positives.
    """

    def __init__(self, topics: list[Topic]):
        self._topics = topics

    def complete_json(self, system: str, user: str) -> dict:
        # Only look at the "Article:" section of the user prompt to avoid
        # matching against the echoed list of topics.
        marker = "\nArticle:\n"
        idx = user.find(marker)
        article_blob = user[idx + len(marker):].lower() if idx != -1 else user.lower()
        best_topic = None
        best_hits = 0
        for t in self._topics:
            hits = sum(1 for kw in t.keywords if kw.lower() in article_blob) + (
                1 if t.name.lower() in article_blob else 0
            )
            if hits > best_hits:
                best_hits = hits
                best_topic = t.name
        score = min(40 + best_hits * 20, 100) if best_hits else 10
        return {
            "score": score,
            "primary_topic": best_topic,
            "one_line_why": "stub: keyword match" if best_hits else "stub: no topical match",
        }


def _parse_json_loose(text: str) -> dict:
    """Try to find a JSON object in the response even if the model slightly misbehaves."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def make_client(settings: Settings, topics: list[Topic] | None = None) -> LLMClient:
    if settings.llm_provider == "stub":
        return StubClient(topics or [])
    if settings.llm_provider == "anthropic":
        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY not set")
        return AnthropicClient(settings.anthropic_api_key, settings.model)
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY not set")
        return OpenAIClient(settings.openai_api_key, settings.model)
    raise ValueError(f"Unknown llm_provider: {settings.llm_provider}")


def score_article(
    article: Article,
    topics: list[Topic],
    client: LLMClient,
    settings: Settings,
) -> ScoreResult:
    user = _build_user_prompt(article, topics, settings.excerpt_chars)
    try:
        raw = client.complete_json(SCORING_SYSTEM, user)
    except Exception as exc:
        return ScoreResult(score=0, primary_topic=None, one_line_why=f"scorer error: {exc}")
    try:
        return ScoreResult(
            score=int(raw.get("score", 0)),
            primary_topic=raw.get("primary_topic") or None,
            one_line_why=(raw.get("one_line_why") or "").strip(),
        )
    except (TypeError, ValueError) as exc:
        return ScoreResult(score=0, primary_topic=None, one_line_why=f"parse error: {exc}")
