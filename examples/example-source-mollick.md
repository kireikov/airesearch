---
title: "On AI Agents, April 2026 Update"
type: source
subtype: blog
topic: ai-agents
authors: ["Ethan Mollick"]
published: 2026-04-18
ingested: 2026-04-24
source_path: "raw/articles_read/mollick-ai-agents-2026-04.pdf"
url: "https://www.oneusefulthing.org/p/on-ai-agents-2026-04"
tags:
  - source
  - topic/ai-agents
  - status/summarised
status: summarised
---

# On AI Agents, April 2026 Update

## Summary

Mollick's quarterly check-in on how AI agents are being used in real organisations. Argues that the "agent" label now spans three distinct things (workflow automators, research assistants, autonomous operators) and that conflating them leads to bad product bets. Makes the case that 2026's viable agents are still overwhelmingly workflow-style, with long-horizon autonomy remaining brittle.

## Key terms introduced or reinforced

- [[chain-of-thought]] — baseline pattern; Mollick treats it as table stakes for any agent.
- [[tool-use]] — central to the "workflow automator" category.
- [[agent-taxonomy-mollick]] — his own three-bucket taxonomy (new concept page).
- [[eval-for-agents]] — argues eval tooling is the main blocker, not capability.

## Main contributions

- Crisp taxonomy that separates "agent" use cases by reliability requirement.
- A usable heuristic: if the task is 80%+ deterministic, don't build an agent — build a workflow.
- Concrete anecdotes from enterprise deployments that clarify where autonomy still fails.

## Critique

- Taxonomy is fresh but unvalidated; overlaps heavily with prior work (e.g. Karpathy's "LLM OS" framing).
- Eval claim is asserted more than evidenced; no benchmarks cited.
- Under-discusses agents that mix deterministic workflow with narrow autonomous escalation — which feels like the actual 2026 production shape.

## Connections

- Extends the [[chain-of-thought]] concept page with the "workflow-first" framing.
- Provides grounding for a new topic-level belief: *autonomy is a spectrum, pick the lowest level that solves the task.*
- Contradicts early-2025 framing on the same blog that predicted broader long-horizon autonomy by this quarter.

## My Notes

*(Researcher-only. Claude reads, never modifies.)*
