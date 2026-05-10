---
id: 15
slug: research-concept-explainer
source: 15-research-concept-explainer.html
title: Interactive concept explainer with live demo and glossary
category: Research
density: medium
interactivity: full-app
triggers: explain concept, interactive explainer, consistent hashing, how it works tutorial, live demo, glossary, teach me, distill explainer, intuition builder
---

# Interactive concept explainer with live demo and glossary

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/15-research-concept-explainer.html`

## When to reach for this

User says something like:
- "Explain consistent hashing with an interactive ring I can play with."
- "Teach me this concept with a live demo and a glossary."
- "Write a Distill-style explainer for X."

## Page

- Max-width: 1100px
- Padding: 56px top / 24px sides / 120px bottom
- Body width vibe: main prose column + 240px glossary sidebar

## Section order

1. `main`:
   - mono eyebrow ("Research & Learning · concept explainer"), serif H1 ("Consistent hashing, in one ring"), lead paragraph with the problem framing in plain language
   - "The trick" H2 + prose introducing the mental model, with `.term` spans (dotted clay underline) marking glossary words
   - `.demo` panel — interactive SVG ring (260×260) on the left, sliders (nodes, keys) and buttons (remove / add / reset) on the right, a `.readout` showing "N nodes · K keys · X moved on last change"
   - Caption beneath the demo explaining what the colored arcs show
   - "Versus mod N" — comparison `<table>` with bad/good cells (rust/olive tinted)
   - "Where you'll meet it" — closing prose with more `.term` references
2. `aside` (right) — "Glossary" `<dl>` of `<dt>` terms (with `data-g`) and `<dd>` definitions; hovering an inline `.term` highlights the matching `<dt>`

## Distinctive design moves

- The demo is the COMMITMENT: a real, deterministic, self-contained SVG visualization (~80 lines of JS) where sliders show *exactly how many keys moved* — the page proves the claim, doesn't just assert it
- Glossary terms are linked bidirectionally: dotted clay underline in prose maps to highlighted `<dt>` via `data-term` ↔ `data-g`. Hover, not click
- Comparison table uses `.bad` / `.good` cell classes (rust / olive tint) — quick visual scan of trade-offs
- Deterministic hash (`fnv-1a` in 5 lines) so the demo is stable on reload — every reader sees the same ring
- "Moved on last change" readout converts the abstract claim ("~1/N keys move") into a concrete number every time you remove a node

## Interactivity (if any)

Substantial JS (~100 lines): sliders rebuild node/key arrays, buttons mutate them, `ownerOf()` does ring lookup, `diffAndRender()` counts moved keys vs `lastOwner` snapshot. Glossary hover wired to `.term` ↔ `<dt>` via dataset attributes.

## Pitfalls

- The demo MUST be deterministic — use a seeded/string hash, not Math.random for positions.
- Don't over-explain the diagram — let interaction teach it; prose says the why, not the how.
- The glossary highlight is hover-only; mobile-tap support is fine to skip.

## Mirrors / siblings

- `14` (feature explainer) explains a specific codebase feature; this teaches a general concept.
