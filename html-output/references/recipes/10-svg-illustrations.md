---
id: 10
slug: svg-illustrations
source: 10-svg-illustrations.html
title: SVG illustration figure sheet
category: Diagrams
density: medium
interactivity: light-toggles
triggers: svg illustrations, hand drawn svg, docs illustrations, figure sheet, download svg, diagram set, header illustrations, inline svg
---

# SVG illustration figure sheet

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/10-svg-illustrations.html`

## When to reach for this

User says something like:
- "Make me three header illustrations for the docs on background jobs."
- "Generate hand-drawn SVG figures I can export individually."
- "Build a figure sheet with one diagram per concept, downloadable."

## Page

- Max-width: 760px
- Padding: 64px top / 24px sides / 96px bottom
- Body width vibe: prose-narrow, vertically stacked figures

## Section order

1. `header` — serif H1, prose lead describing the brief (size, style, palette), mono `.meta` line stating dimensions and constraints ("720 × 320 · inline SVG · no external assets")
2. `<figure>` × N — each contains:
   - `.canvas` wrapper with hairline border, holding the 720×320 SVG with a unique `id="ill-..."`
   - `<figcaption>` with title + descriptive subtitle, plus a "Download SVG" `<button data-target="..." data-filename="...">` aligned right
3. `section.palette` (after the figures) — palette swatches that confirm the lockup used across all illustrations

## Distinctive design moves

- All illustrations share an explicit fixed viewBox (720×320) and a 1px hairline canvas border — they read as a coherent SET, not a grab-bag
- Each SVG has its own embedded `<style>` defining mono and sans classes locally — so a downloaded file looks right standalone
- Stroke widths locked at 1.5–2px and palette restricted to the page tokens; saturated clay used sparingly to mark "the focus element"
- Per-figure Download button exports JUST that SVG (using `data-target` id), not the whole page — figures are reusable artifacts
- Final palette panel reassures the reviewer that the figures were drawn against THE design system, not improvised

## Interactivity (if any)

Small JS: each Download button reads `data-target` to find the SVG by id, serializes via `XMLSerializer`, builds a Blob, and triggers download with the `data-filename`. ~15 lines, vanilla.

## Pitfalls

- Don't break the viewBox uniformity — a figure sheet's value is consistent crops.
- Each figure must be standalone-renderable: inline `<style>` rather than relying on page CSS classes.
- Keep markers (arrowheads) defined inside each `<defs>`, not shared at page level, so downloads survive.

## Mirrors / siblings

- `13` (flowchart-diagram) is one large interactive flow; this is a stack of small static figures meant for export.
- `04`'s SVG flow is embedded in a walkthrough; here the SVG is the point.
