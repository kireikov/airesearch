---
title: "Chain-of-Thought Prompting"
type: concept
topic: ai-agents
created: 2026-04-18
updated: 2026-04-24
maturity: established
related_concepts:
  - "[[self-consistency]]"
  - "[[react-prompting]]"
  - "[[tree-of-thoughts]]"
sources:
  - "[[wei-cot-2022]]"
  - "[[mollick-ai-agents-2026-04]]"
tags:
  - concept
  - topic/ai-agents
  - maturity/established
---

# Chain-of-Thought Prompting

## Definition

A prompting technique where the model is asked to produce intermediate reasoning steps before the final answer, either via few-shot exemplars that show step-by-step solutions or via a zero-shot instruction such as "Let's think step by step."

## Why it matters

CoT consistently lifts performance on multi-step arithmetic, commonsense, and symbolic reasoning benchmarks. It is the simplest technique that reliably unlocks latent reasoning capability in large models and remains a prerequisite building block for most agentic patterns.

## Mechanics

1. **Few-shot CoT**: the prompt contains 2–8 worked examples with explicit reasoning steps between question and answer.
2. **Zero-shot CoT**: a trigger phrase (e.g. *"Let's think step by step"*) induces the same behaviour without exemplars, at modest cost in quality.
3. The generated reasoning is sampled autoregressively — each step is conditioned on the previous, so errors early in the chain propagate.
4. Higher model capacity amplifies the lift from CoT; small models can *degrade* when forced to verbalise reasoning.

## Variants and alternatives

- **Self-Consistency**: sample N reasoning chains, take the majority vote over final answers. Reduces variance.
- **ReAct**: interleave reasoning with tool calls; CoT becomes the "thought" slot in Thought / Action / Observation loops.
- **Tree-of-Thoughts**: explore branching chains with explicit search rather than sampling a single chain.
- **Reasoning models** (o-series, r-series): CoT is produced *internally* during a training-aligned reasoning phase rather than externally prompted.

## Open questions / contested points

- How faithful are verbalised chains to the model's actual computation? (See faithfulness work.)
- Do reasoning-tuned models make prompt-level CoT obsolete, or is it still a useful surface for steerability?
- Latency/cost tradeoffs: is shorter-chain prompting preferable in production agents?

## Sources

- [[wei-cot-2022]] — original paper introducing few-shot CoT.
- [[mollick-ai-agents-2026-04]] — practical framing of CoT as a baseline for agent design.

## Related concepts

- [[self-consistency]] — drop-in upgrade for the sampling strategy.
- [[react-prompting]] — CoT embedded into tool-using loops.
- [[tree-of-thoughts]] — search-based extension.
