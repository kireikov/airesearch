"""Digest composition: write a dated markdown file with buckets."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .config import Settings, Topic
from .scorer import ScoreResult
from .sources.base import Article


@dataclass(frozen=True)
class ScoredArticle:
    article: Article
    score: ScoreResult


def _fmt_date(d) -> str:
    if d is None:
        return "unknown"
    try:
        return d.date().isoformat()
    except AttributeError:
        return str(d)


def compose_digest(
    scored: list[ScoredArticle],
    topics: list[Topic],
    settings: Settings,
    today: date | None = None,
    total_reviewed: int | None = None,
) -> str:
    today = today or date.today()
    total = total_reviewed if total_reviewed is not None else len(scored)

    # sort by score desc, newest first as tiebreaker
    scored_sorted = sorted(
        scored,
        key=lambda s: (-s.score.score, -(s.article.published.timestamp() if s.article.published else 0)),
    )
    top = scored_sorted[: settings.top_n]
    high = [s for s in top if s.score.score >= settings.bucket_high]
    medium = [s for s in top if settings.bucket_medium <= s.score.score < settings.bucket_high]
    tail = [s for s in top if s.score.score < settings.bucket_medium]

    lines: list[str] = []
    lines.append("---")
    lines.append(f'title: "Digest — {today.isoformat()}"')
    lines.append("type: digest")
    lines.append(f"created: {today.isoformat()}")
    lines.append(f"topics_active: [{', '.join(t.name for t in topics)}]")
    lines.append("tags:")
    lines.append("  - digest")
    lines.append("---")
    lines.append("")
    lines.append(f"# Research Digest — {today.isoformat()}")
    lines.append("")
    lines.append(
        f"_{len(top)} of {total} articles surfaced. Scored against your active topics._"
    )
    lines.append("")

    lines.append(f"## 🎯 High relevance (score ≥{settings.bucket_high})")
    if not high:
        lines.append("")
        lines.append("_Nothing hit the high bar today._")
    for idx, s in enumerate(high, start=1):
        a = s.article
        lines.append("")
        lines.append(f"### {idx}. [{a.title}]({a.url}) — {s.score.score}")
        meta = f"- **Source:** {a.source_name}"
        if a.published:
            meta += f" · {_fmt_date(a.published)}"
        lines.append(meta)
        if s.score.primary_topic:
            lines.append(f"- **Primary topic:** {s.score.primary_topic}")
        if s.score.one_line_why:
            lines.append(f"- **Why:** {s.score.one_line_why}")
        if a.excerpt:
            snippet = a.excerpt[:320].rstrip()
            if len(a.excerpt) > 320:
                snippet += "…"
            lines.append(f"- **Excerpt:** {snippet}")

    lines.append("")
    lines.append(f"## 📎 Worth a look ({settings.bucket_medium}–{settings.bucket_high - 1})")
    if medium:
        for s in medium:
            a = s.article
            why = f" — {s.score.one_line_why}" if s.score.one_line_why else ""
            lines.append(f"- **{s.score.score}** · [{a.title}]({a.url}) · {a.source_name}{why}")
    else:
        lines.append("_Nothing in this bucket today._")

    lines.append("")
    lines.append(f"## 📰 Also ran (<{settings.bucket_medium})")
    if tail:
        lines.append("<details><summary>Expand</summary>")
        lines.append("")
        for s in tail:
            a = s.article
            lines.append(f"- **{s.score.score}** · [{a.title}]({a.url}) · {a.source_name}")
        lines.append("")
        lines.append("</details>")
    else:
        lines.append("_Clean skim today._")

    lines.append("")
    return "\n".join(lines)


def write_digest(content: str, digest_dir: Path, today: date | None = None) -> Path:
    today = today or date.today()
    digest_dir.mkdir(parents=True, exist_ok=True)
    path = digest_dir / f"{today.isoformat()}.md"
    path.write_text(content, encoding="utf-8")
    return path
