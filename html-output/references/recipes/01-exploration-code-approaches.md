---
id: 01
slug: exploration-code-approaches
source: 01-exploration-code-approaches.html
title: Three approaches — code variants side-by-side
category: Exploration
density: medium
interactivity: none
triggers: compare code approaches, three ways to do X, code variants, tradeoffs, pros and cons, debounce options, implementation options, side by side code
---

# Three approaches — code variants side-by-side

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/01-exploration-code-approaches.html`

## When to reach for this

User says something like:
- "Show me three different ways to implement X with tradeoffs."
- "Compare a few options for this code change before I pick one."
- "Lay out N implementation variants side by side."

## Page

- Max-width: 1360px
- Padding: 56px top / 32px sides / 96px bottom
- Body width vibe: wide grid, three equal code columns

## Section order

1. `header.page-head` — eyebrow, serif H1, prompt-box reproducing the original ask
2. `section.approaches` — 3-up grid of `<article class="approach">`, each containing approach-head (numbered chip + title + one-line subtitle), dark code panel, two-column pros/cons table, footer chips for bundle/testability/reuse/SSR
3. `aside.reco` — prose recommendation calling out which approach to take and when to revisit the others

## Distinctive design moves

- Numbered approach chip (`01`/`02`/`03`) in oat-filled pill, set inline with the serif H2
- Dark slate code panel (`#141413`) with warm-syntax tokens (clay keywords, olive strings, mono comments)
- Two-column pros/cons table with olive vs clay 6px dots — no checkmarks, no icons
- Footer chip row of four metadata pills (Bundle / Testability / Reuse / SSR) using bold value text
- Prompt-box at top reproducing the original user prompt verbatim — anchors the page as a response

## Interactivity (if any)

None — pure CSS + semantic HTML. Collapses to single column under 1100px.

## Pitfalls

- Don't use a light code panel — the dark slate is what makes the grid readable at a glance.
- Don't skip the prompt-box; it frames the page as "answer to a question" rather than docs.
- Always exactly 3 columns at wide width. 2 reads as A/B test, 4+ breaks the rhythm.

## Mirrors / siblings

- `02` is the visual-design sibling (renders artboards instead of code).
- `16` (implementation plan) is downstream of this: after you pick an approach, you plan it.
