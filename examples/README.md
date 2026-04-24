# Examples

Anonymised artifacts showing what the three parts of AIResearch actually produce.

| File | Source | What it shows |
|---|---|---|
| [`example-digest.md`](example-digest.md) | **Scout** (machine-written) | A live digest generated against the default `topics.yaml` + `sources.yaml`, using the offline `stub` scorer. Shows the high / medium / tail bucket structure. |
| [`example-concept-chain-of-thought.md`](example-concept-chain-of-thought.md) | **Claude** via vault/CLAUDE.md | A fleshed-out concept page with frontmatter, mechanics, variants, open questions, grounding sources, and related concepts. |
| [`example-source-mollick.md`](example-source-mollick.md) | **Claude** via vault/CLAUDE.md | A source summary with frontmatter, critique, connections back into the wiki, and a protected "My Notes" section. |

The three together demonstrate the end-to-end loop:

1. **Scout** (Python pipeline) reads RSS feeds → writes a daily digest.
2. You pick an article → drop PDF/notes into `vault/raw/articles_read/`.
3. **Claude** (via `vault/CLAUDE.md`) reads the source → creates a source page → creates / updates concept pages → links everything.
4. Your wiki compounds. Every question you ask next week is answered against this accumulated structure, not against raw PDFs.
