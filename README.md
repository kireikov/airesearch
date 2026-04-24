# 🔬 airesearch

> A daily scout that watches your favourite AI blogs, scores each article against your current research topics with an LLM, and writes a dated digest into an Obsidian vault. Claude then compiles anything you actually read into a living wiki.
>
> Built as an AI-PM portfolio piece. Applies the **"LLM as wiki compiler, not RAG retriever"** pattern from [study-vault-template](https://github.com/kireikov/study-vault-template) to research work.

---

## What it does

Two halves, one vault:

### A. Scout (Python, scheduled)

```
topics.yaml ──▶ RSS adapters ──▶ Claude Haiku relevance scorer ──▶ digest.md
sources.yaml                                                            │
settings.yaml                                                           ▼
                                                         vault/wiki/digests/
                                                           2026-04-24.md
```

Every morning Mon–Sat the scout pulls the latest items from your curated RSS sources, dedupes against past runs, scores each article 0–100 against your topic list, and writes the top-N as a three-bucket digest (high ≥80 · medium 60–79 · also-ran <60).

### B. Vault (Claude, interactive)

```
you drop PDF / .md into vault/raw/articles_read/
  ▼
Claude reads vault/CLAUDE.md → ingests the article → writes:
  - vault/wiki/sources/<slug>.md  (source summary, critique, connections)
  - vault/wiki/concepts/<slug>.md (new or updated concept pages)
  - wikilinks between them
  - updates index.md, opmemory.md, log.md
```

The digest points you at what's worth reading. The vault compiles what you actually read into a structured, linked, compounding wiki.

---

## Why this pattern

Most LLM-on-documents setups look like RAG: you upload files, the LLM retrieves chunks at query time, generates an answer, forgets everything. Knowledge re-discovered on every question.

This flips the contract: the LLM **compiles** knowledge into a persistent wiki once. Questions next week are answered against the accumulated wiki, not against raw PDFs. Cross-references already exist. Contradictions have been flagged.

The operator manual lives in [`vault/CLAUDE.md`](vault/CLAUDE.md) (~270 lines): session protocol, YAML schema, tag taxonomy, 5 workflows, 10 hard constraints.

---

## Quick start

### Prerequisites
- Python 3.11+
- An Anthropic API key (for Claude Haiku as the scorer — cheapest viable default)

### 1. Install
```bash
git clone https://github.com/kireikov/airesearch.git
cd airesearch
python -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env  # then fill in ANTHROPIC_API_KEY
```

### 2. Configure
Edit three YAML files in [`config/`](config/):

| File | Owns |
|---|---|
| [`topics.yaml`](config/topics.yaml) | Your research topics with optional keywords and weights |
| [`sources.yaml`](config/sources.yaml) | RSS feeds to watch |
| [`settings.yaml`](config/settings.yaml) | `top_n`, bucket thresholds, timezone, LLM provider/model |

Defaults ship with: 4 topics (AI agents · AI PM · robotics-with-VLA · LLM evals) and 5 active RSS sources (Andrej Karpathy · DeepMind · BAIR · Ethan Mollick · Eugene Yan).

### 3. Run
```bash
# offline smoke test — no LLM calls, no key needed
python -m airesearch --dry-run

# real run
python -m airesearch
```

The digest lands at `vault/wiki/digests/<date>.md`. Open `vault/` in Obsidian to browse it.

### 4. Schedule
Two options, both included:

- **Cron** (local/VPS): `0 8 * * 1-6 cd /path/to/airesearch && .venv/bin/python -m airesearch`
- **GitHub Actions**: [`daily.yml`](.github/workflows/daily.yml) runs Mon–Sat 05:00 UTC and commits the digest back to `main`. Add `ANTHROPIC_API_KEY` as a repo secret.

### 5. Point Claude at the vault
Start a Claude Code / Claude Desktop session in this repo with read/write access to `vault/`. Claude will read `vault/CLAUDE.md` and follow the Session Start Protocol. Then drop an article you want to read deeply into `vault/raw/articles_read/` and ask Claude to ingest it.

---

## Repo layout

```
airesearch/
├── README.md
├── LICENSE  .env.example  .gitignore  pyproject.toml
├── .github/workflows/
│   ├── ci.yml                      # pytest + ruff
│   └── daily.yml                   # scheduled scout run + auto-commit
├── src/airesearch/
│   ├── __main__.py                 # CLI
│   ├── config.py                   # YAML loaders + dataclasses
│   ├── sources/
│   │   ├── base.py                 # Article + SourceAdapter protocol
│   │   └── rss.py                  # RSS/Atom adapter
│   ├── scorer.py                   # Anthropic / OpenAI / stub clients
│   ├── digest.py                   # Markdown composition
│   ├── seen.py                     # URL dedup store
│   └── runner.py                   # Orchestrator
├── tests/                          # 8 tests, all green
├── config/
│   ├── topics.yaml  sources.yaml  settings.yaml
├── vault/
│   ├── CLAUDE.md                   # operator manual for Claude
│   ├── raw/articles_read/          # you drop PDFs / .md here
│   └── wiki/
│       ├── opmemory.md  index.md  log.md
│       ├── digests/                # scout writes here
│       ├── concepts/               # Claude writes here on ingest
│       └── sources/                # Claude writes here on ingest
└── examples/
    ├── example-digest.md
    ├── example-concept-chain-of-thought.md
    └── example-source-mollick.md
```

See [`examples/`](examples/) for realistic output at each stage.

---

## Design decisions

1. **RSS first, scraping later.** Every source on the v0.1 list has an RSS feed. Scraping blog homepages is brittle; we wait for RSS or user-supplied feeds.
2. **Claude Haiku for scoring.** ~$0.01/day at 50 articles. If quality is insufficient, `model:` in `settings.yaml` swaps to Sonnet, Opus, or GPT-4o-mini — the `scorer.LLMClient` interface is provider-agnostic.
3. **Dedup via URL set.** `seen-articles.json` at repo root. Small, diffable, survives repo moves.
4. **Human gate between digest and ingest.** Scout never auto-ingests. Only files you actively place in `raw/articles_read/` get compiled into the wiki. This is deliberate: the wiki is the high-trust layer.
5. **One YAML, three responsibilities.** Topics, sources, and settings are separate files because they change at different cadences (topics: monthly; sources: quarterly; settings: rarely).
6. **Obsidian is the IDE, Claude is the programmer, the wiki is the codebase.** Same framing as [study-vault-template](https://github.com/kireikov/study-vault-template).

---

## What's next

v0.2 candidates:

- Email/Telegram notification that the digest is ready.
- An IMAP source adapter so the Andrew Ng "The Batch" newsletter can be ingested after email subscription (no public RSS as of 2026-04).
- Cross-source deduplication (same article on multiple feeds).
- Eval harness for the scorer: compare Haiku / Sonnet / GPT-4o-mini on a held-out labelled set.
- arXiv adapter for paper feeds (stub class already in place).

---

## About

Built by [Andrey Kireykov](https://github.com/kireikov) — product manager with 20 years of experience, currently building AI products end-to-end. Part of an AI-PM portfolio alongside [study-vault-template](https://github.com/kireikov/study-vault-template) and (soon) `aibirthday`.

## License

MIT — see [LICENSE](LICENSE).
