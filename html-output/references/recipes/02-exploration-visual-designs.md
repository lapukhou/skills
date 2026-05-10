---
id: 02
slug: exploration-visual-designs
source: 02-exploration-visual-designs.html
title: Visual directions — live artboard exploration
category: Exploration
density: medium
interactivity: light-toggles
triggers: visual directions, design exploration, empty state options, artboards, mockup variants, render live, light dark toggle, compare designs, UI variants
---

# Visual directions — live artboard exploration

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/02-exploration-visual-designs.html`

## When to reach for this

User says something like:
- "Explore four visual directions for our empty state."
- "Show me a few design variants live so I can compare tone and density."
- "Render these options on both light and dark so I can see them in context."

## Page

- Max-width: 1240px
- Padding: 48px top / 32px sides / 96px bottom (page); toolbar is full-width sticky
- Body width vibe: 2×2 artboard grid with live rendered mockups

## Section order

1. `.toolbar` — sticky top bar with mono "title", segmented control for Light/Dark background, optional density toggle
2. `header.page-head` — eyebrow, serif H1, prompt-box quoting the brief
3. `section.board` — 2-column grid of `<article class="artboard">`. Each has a corner `.tag` ("A — Minimal"), a fixed-height `.stage` rendering the live UI, and a rationale paragraph beneath

## Distinctive design moves

- Sticky toolbar with segmented Light/Dark toggle that actually swaps `.stage.dark` class via tiny JS
- Each artboard renders a *real* live component (typography, SVG spot illustration, animated floating cards, ordered list) — not a screenshot
- Corner-pinned mono `.tag` chip ("A — Minimal", "B — Illustrated") in oat, top-left of artboard
- Fixed 280px stage height keeps four very different mockups visually weighted equally
- Rationale prose lives outside the stage, so the stage stays pure mockup surface

## Interactivity (if any)

Tiny JS: one radio-segmented control toggles `.dark` on all `.stage` elements. About 5 lines, no dependencies.

## Pitfalls

- Don't render screenshots — the whole point is live HTML/SVG that survives a theme toggle.
- Keep stages a uniform fixed height; varying heights make some directions look "winning" by accident.
- Tag goes top-left only. Don't move it into the stage itself.

## Mirrors / siblings

- `01` is the code-variant sibling.
- `06` (component variants) is for one component in many states — this is for many directions of one component.
