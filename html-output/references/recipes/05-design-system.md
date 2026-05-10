---
id: 05
slug: design-system
source: 05-design-system.html
title: Design system reference page
category: Design
density: medium
interactivity: none
triggers: design system, tokens, design tokens, swatch grid, type scale, color palette, spacing scale, style guide, component reference
---

# Design system reference page

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/05-design-system.html`

## When to reach for this

User says something like:
- "Generate a design tokens page I can hand to designers."
- "Make a style guide showing our colors, type, spacing, radii."
- "Pull together a reference for the design language."

## Page

- Max-width: 980px
- Padding: 56px top / 24px sides / 96px bottom
- Body width vibe: single column reference, scroll-and-skim

## Section order

1. `header` — serif H1 "Design system", small grey subtitle citing the source files (`src/styles/tokens.ts`)
2. `section#color` — grouped swatch grids (Primary, Neutral, Semantic), each swatch = 64×64 chip + mono hex + mono CSS variable name
3. `section#typography` — type scale with live specimen text per row, mono metadata column (size/leading/weight)
4. `section#spacing` — spacing scale rendered as visualized bars/blocks at each size
5. `section#shape` — radius/border/elevation samples
6. `section#components` — small inventory of canonical component examples

## Distinctive design moves

- Each section starts with serif H2 followed by a 1px `hr.rule` underline — never both, never just one
- Swatch sub-groups have a mono uppercase label (e.g. "Primary") above an auto-fill grid — feels like a printed swatch book
- The ivory (#FAF9F5) and white swatches keep their hairline border so they're visible against the page; saturated swatches drop their border via `.no-border`
- Type specimen uses real product copy ("Plan the week ahead"), not Lorem — the scale must sound like the product
- Every token shows BOTH the hex AND the CSS variable name, so the page is grep-able for either

## Interactivity (if any)

None — pure CSS + semantic HTML. Sections have IDs for direct linking.

## Pitfalls

- Don't blend the swatch groups into one big grid; the Primary/Neutral/Semantic split is what makes it readable.
- Keep the token name (`--clay`) on every swatch — without it, the page can't be used to write code.
- Do not invent new colors; this is a reference *of* what exists, not exploration.

## Mirrors / siblings

- `06` (component variants) is a deeper drill on one component, with live controls. This is the canonical token reference.
