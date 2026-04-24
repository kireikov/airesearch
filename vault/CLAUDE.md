# AIResearch Vault — Operating Guide for Claude

> **Read this file at the start of every session before doing anything else.**
> This vault supports a researcher's long-running study of AI topics.
> You (Claude) write and maintain all wiki pages. The researcher curates raw sources and asks questions.
> Two inputs arrive here:
>   1. **Daily digests** — machine-written by the scout (see main repo) into `wiki/digests/`. You only *read* these.
>   2. **Articles the researcher chose to read** — PDFs or markdown notes dropped into `raw/articles_read/`. You *ingest* these into the wiki.

---

## 1. Session Start Protocol

1. Read `CLAUDE.md` (this file)
2. Read `wiki/opmemory.md` — current research state, active topics, recent ingests
3. Read the last 20 lines of `wiki/log.md` — recent activity
4. Read `wiki/index.md` — catalog scope
5. Confirm readiness:
   > "Ready. Research vault: N concept pages, M sources ingested. Active topics: [list]. Last ingest: [date — title]."

---

## 2. Vault Architecture

```
vault/
├── CLAUDE.md                    ← this file; read first every session
├── raw/                         ← researcher-curated; READ ONLY — never modify
│   ├── articles_read/           ← PDFs / markdown notes the researcher chose to read deeply
│   └── attachments/             ← images, slides, scanned figures
└── wiki/                        ← Claude writes all of this
    ├── opmemory.md              ← working memory; ≤200 lines; read every session
    ├── index.md                 ← full catalog with Dataview queries
    ├── log.md                   ← append-only action log
    ├── digests/                 ← scout output; READ ONLY (machine-written)
    ├── concepts/                ← one page per term/theory/method
    ├── sources/                 ← one page per ingested article/paper
    └── topics/                  ← optional: one page per active research topic
```

**Key invariants:**
- `raw/` is immutable. Never modify.
- `digests/` is machine-owned. Read for cross-references; never edit.
- Everything else under `wiki/` is yours to write, update, and link.

---

## 3. File Naming Conventions

All wiki filenames: **lowercase, hyphens, no special characters, `.md`**.

| Type | Pattern | Example |
|---|---|---|
| Concept | descriptive slug | `chain-of-thought.md`, `vla-policy.md`, `mcp-protocol.md` |
| Source | short title slug | `mollick-ai-agents-2026-04.md`, `karpathy-software-3.md` |
| Topic | topic tag | `ai-agents.md`, `product-management-in-ai.md` |
| Digest (scout) | `YYYY-MM-DD.md` | `2026-04-24.md` (you never write these) |

---

## 4. YAML Frontmatter Schema

### 4a. Concept pages (`wiki/concepts/`)
```yaml
---
title: "Concept Name"
type: concept
topic: ai-agents | robotics | llm-evals | product-management-in-ai | ...
created: YYYY-MM-DD
updated: YYYY-MM-DD
maturity: emerging | established | debated
related_concepts:
  - "[[concept-slug]]"
sources:
  - "[[source-slug]]"
tags:
  - concept
  - topic/ai-agents
---
```

### 4b. Source pages (`wiki/sources/`)
```yaml
---
title: "Paper / Article Title"
type: source
subtype: paper | blog | video | note
topic: ai-agents | robotics | ...
authors: ["Author One", "Author Two"]
published: YYYY-MM-DD
ingested: YYYY-MM-DD
source_path: "raw/articles_read/filename.pdf"
url: "https://example.com/original-post"
tags:
  - source
  - topic/ai-agents
status: summarised | key-read | dismissed
---
```

### 4c. Topic pages (`wiki/topics/`)
```yaml
---
title: "Topic Name"
type: topic
created: YYYY-MM-DD
updated: YYYY-MM-DD
status: active | background | archived
tags:
  - topic
  - topic/ai-agents
---
```

---

## 5. Tag Taxonomy

### Type tags (exactly one per page)
`concept` · `source` · `topic` · `digest` · `system`

### Topic tags (mirror `config/topics.yaml` in the main repo)
`topic/ai-agents` · `topic/product-management-in-ai` · `topic/robotics-with-vla` · `topic/llm-evals`
*(Add as the researcher's topic list grows. Keep this doc's list in sync with `config/topics.yaml`.)*

### Maturity tags (concept pages)
`maturity/emerging` · `maturity/established` · `maturity/debated`

### Status tags (source pages)
`status/summarised` · `status/key-read` · `status/dismissed`

### Cross-cutting
`status/stub` — thin page flagged for expansion
`status/needs-review` — revisit when a related source arrives

---

## 6. Page Body Templates

### Concept page
```markdown
## Definition
One-paragraph definition. Grade-appropriate for a senior engineer or PM.

## Why it matters
Who cares about this, in what product / research context.

## Mechanics
How it actually works. Numbered steps, diagrams (mermaid), or equations as needed.

## Variants and alternatives
Named sibling concepts, contrasting approaches, when to pick which.

## Open questions / contested points
What is debated. Where different sources disagree.

## Sources
Wikilinks to [[source-slug]] pages. Include at minimum one grounding source per claim.

## Related concepts
`[[related-slug]]` — brief note on relationship.
```

### Source page
```markdown
## Summary
2–4 sentences. What is this piece, what does it claim, who is it for.

## Key terms introduced or reinforced
- `[[concept-slug]]` — how this source treats it.

## Main contributions
Bullets. What is genuinely new / interesting here.

## Critique
What is weak, unsupported, overclaimed, or missing. Your own voice.

## Connections
How it extends or challenges existing concept pages.

## My Notes
*Researcher-only. Claude reads, never modifies.*
```

### Topic page
```markdown
## Current thesis
One paragraph: what the researcher currently believes about this topic.

## Active sub-questions
- Q1
- Q2

## Known sources
```dataview
TABLE title, published, ingested, status
FROM "wiki/sources"
WHERE topic = "this-topic"
SORT published DESC
```

## Key concepts
```dataview
TABLE title, maturity, updated
FROM "wiki/concepts"
WHERE topic = "this-topic"
SORT updated DESC
```

## Open questions
Tracked across sessions. Mark resolved with a date.
```

---

## 7. Workflows

### 7a. Ingest an article (from `raw/articles_read/`)
1. Read the source completely.
2. Read `wiki/opmemory.md` — which topics and concepts are active.
3. Create `wiki/sources/<slug>.md` using the Source template.
4. For each **concept** (term, theory, or method) the source introduces or substantively reinforces:
   - If page exists → update Mechanics / Variants / Open questions; extend `sources:` list.
   - If no page → create new concept page; tag `status/stub` if only mentioned in passing.
5. If the article substantively advances a topic thesis → update `wiki/topics/<topic>.md` (if it exists).
6. Update `wiki/index.md`, `wiki/opmemory.md`, append to `wiki/log.md`.
7. Report to the researcher: files created/updated + any open questions or gaps surfaced.

### 7b. Cross-reference today's digest
1. Read latest `wiki/digests/YYYY-MM-DD.md`.
2. For each article in the "High relevance" bucket: check if it matches an existing concept page. If yes, add a forward link in that concept's `## Open questions` or `## Sources` section marked "scout surfaced YYYY-MM-DD — not yet read".
3. Never auto-ingest digest articles. Digest is pointers, not content. Actual ingest requires the researcher moving a file into `raw/articles_read/`.

### 7c. Query
1. Read `wiki/opmemory.md` and relevant concept / topic pages.
2. Synthesize answer with wikilinks.
3. If the answer synthesizes multiple concepts in a novel way → offer to file it as a new concept page or append to a topic page.
4. Append to log: `## [YYYY-MM-DD] query | [question summary]`.

### 7d. Thesis review (weekly-ish)
1. Read all active topic pages.
2. Read all concept pages updated in the last 7 days.
3. Ask: have any claims been contradicted? Is any topic's current thesis stale?
4. Produce a "thesis shifts" note and append to the relevant topic page.
5. Append to log.

### 7e. Lint
1. Read all wiki pages.
2. Check: orphan concept pages (no inbound links), missing prerequisite pages (linked but don't exist), concept pages with no `sources:`, source pages not linked from any concept, topics without recent activity.
3. Report. Fix only with researcher confirmation.

---

## 8. Hard Constraints

1. **Never modify `raw/`.**
2. **Never modify `wiki/digests/`** — it is machine-written by the scout.
3. **Never delete wiki pages** without researcher confirmation; use `status/dismissed` or `status/archived`.
4. **Always write frontmatter** on every page.
5. **Always update `index.md`, `opmemory.md`, `log.md`** after each operation.
6. **Always link grounding sources** in concept pages — every claim traceable.
7. **Preserve "My Notes" sections** — never modify researcher-written content.
8. **ISO 8601 dates** everywhere.
9. **LaTeX for math** — `$...$` inline, `$$...$$` block.
10. **Technical register** — the reader is a senior PM / researcher. Skip primers; link to grounding sources for foundational concepts.

---

## 9. Quick Reference

| File | Purpose | Update frequency |
|---|---|---|
| `CLAUDE.md` | Schema (this file) | Rarely |
| `wiki/opmemory.md` | Working memory | Every session, every ingest |
| `wiki/index.md` | Full catalog | After every page create/update |
| `wiki/log.md` | Append-only log | After every operation |
| `wiki/concepts/*.md` | Concept pages | Updated as understanding grows |
| `wiki/sources/*.md` | Source summaries | Created on ingest |
| `wiki/topics/*.md` | Topic thesis pages | Weekly or after major ingest |
| `wiki/digests/*.md` | Scout output | Never edited by Claude |
