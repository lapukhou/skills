---
id: 13
slug: flowchart-diagram
source: 13-flowchart-diagram.html
title: Annotated clickable flowchart
category: Diagrams
density: medium
interactivity: full-app
triggers: flowchart, deploy pipeline, ci cd diagram, decision flow, click a step, gate diamond, rollback path, annotated flow, pipeline visualization
---

# Annotated clickable flowchart

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/13-flowchart-diagram.html`

## When to reach for this

User says something like:
- "Draw the deploy pipeline as an annotated flowchart."
- "Show me the CI flow with clickable steps that reveal what each does."
- "Diagram what happens between git push and a healthy production deploy."

## Page

- Max-width: 980px
- Padding: 56px top / 24px sides / 96px bottom
- Body width vibe: chart-left + side-panel-right, single-column on narrow

## Section order

1. `header` — mono eyebrow ("Illustrations & Diagrams · Flowchart"), serif H1 with inline `<code>git push</code>`, lead prose explaining the source ("drawn from `.github/workflows/`") and the interaction ("click any step")
2. `.layout` two-column grid:
   - left: `.canvas` panel containing a large vertical SVG flow (620×920) with rectangular process nodes, diamond `gate` nodes, terminal `term` nodes, success/failure paths in olive/rust. Below: `.legend` row mapping shape/color to meaning
   - right: `aside#panel` (sticky-ish) — starts with "Click a step →" hint, then a populated detail (H3 title, mono meta line, prose body, dark `<pre>` code snippet showing the relevant YAML)

## Distinctive design moves

- The diamond decision-gate (`pass?`, `SLO ok?`) is drawn as an actual `<path>` rhombus, not a styled rectangle — encodes meaning in shape
- Three colored arrowhead markers in `<defs>` (gray default, rust failure, olive success) — failure paths visibly bend off-axis
- Each node is a `<g class="node" data-k="...">` — clicking sets the detail panel from a JS `DETAIL` map keyed by `data-k`
- The detail panel pairs prose with the EXACT YAML snippet from the workflow file — diagram is grounded in real config
- One terminal node is `✅ Deploy complete` (olive) and another is `Auto-rollback` (rust) — two-ended success/failure pairing reinforces the gate semantics

## Interactivity (if any)

JS: clicking any `.node` reads `data-k`, looks up a `DETAIL[k]` object, and renders title/meta/body/code into the right panel. ~20 lines, vanilla. Initial state is "git push main".

## Pitfalls

- Don't make every node clickable-with-no-detail. If a step is shown, it earns a detail entry.
- Use shape AND color to convey type (rect vs diamond vs rounded terminal) — color alone won't print.
- Keep code snippets in the panel TRUE — pseudo-YAML breaks credibility.

## Mirrors / siblings

- `04` (code understanding) is a diagram embedded in prose; this is a diagram with a detail panel.
- `10` is for static figure-sheets; `13` is for one interactive diagram.
