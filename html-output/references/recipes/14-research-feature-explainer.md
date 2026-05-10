---
id: 14
slug: research-feature-explainer
source: 14-research-feature-explainer.html
title: Feature-summary explainer with TOC and collapsibles
category: Research
density: high
interactivity: light-toggles
triggers: feature explainer, how it works, internal docs, rate limiting docs, request path, tldr feature summary, tabs example, faq docs
---

# Feature-summary explainer with TOC and collapsibles

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/14-research-feature-explainer.html`

## When to reach for this

User says something like:
- "Explain how rate limiting works in our API as internal docs."
- "Write a feature summary with TL;DR, step-by-step path, config snippet, gotchas, FAQ."
- "I want a one-page docs explainer with a left-nav table of contents."

## Page

- Max-width: 1100px
- Padding: 56px top / 24px sides / 120px bottom
- Body width vibe: 200px sticky left nav + main prose column

## Section order

1. `nav` (left, sticky) — mono "ON THIS PAGE" label, list of anchor links with two indent levels (`a` and `a.l2`). At the bottom, a "Files read" group showing the source paths in mono
2. `main`:
   - `header` — mono eyebrow ("Research & Learning · feature summary"), serif H1 with inline `<code>`, `.tldr` callout box
   - "The request path, step by step" — series of `<details>` (numbered "1 · ... 2 · ..."), each summary has the step title plus a right-aligned mono file:line ref, body has prose explaining what runs there
   - "Configuring a limit on your route" — `.tabs` widget with three tabs (limits.yaml / route.ts / client response), each tab a syntax-highlighted `<pre>`
   - `.callout` info bar with a star icon
   - "Gotchas" — bulleted list of three sharp-edged warnings
   - "FAQ" — `<dl>` of question/answer pairs

## Distinctive design moves

- Left nav has TWO indent levels mirroring `<h2>` → `<details>` step structure — a real table of contents, not a list of links
- Each `<details>` summary has a right-aligned mono `.where` (file path:line) — answers "where in the codebase" before you expand
- Tabs widget is dense: tabbar buttons + multiple `<pre>` panes, only the `.on` pane visible. Each tab is a different artifact (config, code, response) for the same example
- `.tldr` callout uses oat tint and a bold "TL;DR" inline label — gets the executive summary above the fold
- Files-read section in the nav is honest about what the doc was derived from — auditable provenance

## Interactivity (if any)

Small JS (~12 lines): for each `[data-tabs]`, clicking a button removes `.on` from sibling buttons + panes and adds it to the clicked button and the matching pane.

## Pitfalls

- The step `<details>` should NOT all be open by default — the page should read as a TOC of expandable steps. Keep step 1 open as a primer.
- File-path references must be real (`middleware/ratelimit.ts:21`), not vibes.
- TL;DR must work alone — assume the reader stops there.

## Mirrors / siblings

- `15` (concept explainer) teaches an idea with an interactive demo; this documents a specific feature in a specific codebase.
- `04` (code understanding) is the deep-walkthrough sibling.
