---
id: 06
slug: component-variants
source: 06-component-variants.html
title: Component variant matrix with live controls
category: Design
density: high
interactivity: full-app
triggers: component variants, variant matrix, card variants, button states, props playground, live controls, sliders, prop combo, design tokens live
---

# Component variant matrix with live controls

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/06-component-variants.html`

## When to reach for this

User says something like:
- "Show me every variant of our Card component in one place."
- "Build a playground where I can tweak padding and border live."
- "I want a prop matrix I can hover to see the exact JSX combo."

## Page

- Max-width: 1100px
- Padding: 0 top / 28px sides / 80px bottom
- Body width vibe: app-like; sticky toolbar plus dense card grid

## Section order

1. `header` — serif H1 "Card variant matrix", short prose explaining "hover a variant to see its prop combo"
2. `.toolbar` (sticky) — three `.control` groups: Padding range slider, Border radio-group (none/hairline/solid), Show-shadow checkbox; with mono value readouts
3. `.grid#grid` — 6 `.cell` blocks (A Flat, B Outlined, C Elevated, ...) each containing a variant-label, the live `.card` rendering the same content, and a `variant-note` describing best use
4. Snippet overlay/tooltip — each card carries a `data-snippet` JSX snippet shown on hover

## Distinctive design moves

- Toolbar controls drive CSS custom properties (`--card-pad`, `--card-border`, `--card-shadow`) so all 6 variants update together — one slider rules the matrix
- Range slider thumb is solid clay (`#D97757`); track is gray-300. Tiny, matched to the page palette
- Each `.card` carries a `data-snippet` attribute with the actual JSX (`<Card variant="..." padding={PAD}>`) — hover shows code, not just visuals
- Same fake card content ("Weekly planning · 12 tasks · due Friday") repeats across all 6, so variant differences are isolated
- A/B/C/... labels in mono with middot separator ("A · Flat") above each cell — typewriter rhythm

## Interactivity (if any)

JS wires up: range input -> sets `--card-pad`; radio group -> sets `--card-border`; checkbox -> toggles `--card-shadow`. Hover/focus on a card reveals its `data-snippet` in a tooltip with the live PAD/BORDER values substituted in. Vanilla, ~40 lines.

## Pitfalls

- Don't repeat the snippet inline in HTML — keep it in `data-snippet`, substitute live values on render.
- All 6 variants must render the IDENTICAL content; only structural treatment differs.
- The toolbar must be sticky, or the controls lose their job as you scroll through variants.

## Mirrors / siblings

- `05` is the canonical token reference; this is the variant playground for one component.
- `19` (feature flags) is a similar control panel pattern, but for boolean app state, not visual props.
