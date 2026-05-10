---
id: 04
slug: code-understanding
source: 04-code-understanding.html
title: Architecture walkthrough with diagram and callstack
category: Code Review
density: high
interactivity: light-toggles
triggers: how does X work, code walkthrough, architecture explainer, trace request flow, auth flow, callstack walkthrough, codebase tour, explain this module
---

# Architecture walkthrough with diagram and callstack

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/04-code-understanding.html`

## When to reach for this

User says something like:
- "Explain how authentication flows through this codebase."
- "Walk me through what happens when a request hits /api/X."
- "Give me an architecture note I can hand to a new hire."

## Page

- Max-width: 1080px
- Padding: 48px top / 24px sides / 80px bottom
- Body width vibe: main column + 280px sticky sidebar; mixed prose / diagram / code

## Section order

1. `header` (spans both columns) — repo line, serif H1, prose summary that names the single trust boundary
2. `main` left column:
   - "Request path" — `.diagram-panel` containing an inline SVG flow with boxes, arrows, marker arrowheads, and one "hot" (clay-tinted) box marking the trust boundary
   - "Callstack walkthrough" — numbered `.step` rows (avatar-style mono badge + file-path:line-range + prose + collapsible source `<details.snippet>`). One step has `.hot` modifier matching the hot diagram box
3. `aside` right column (sticky):
   - `.panel` "Key files" — list of mono paths with one-line descriptions
   - `.gotchas` — bullet list of things-that-will-bite-you

## Distinctive design moves

- One single concept ("trust boundary") is highlighted in clay in BOTH the SVG diagram and the matching step — visual rhyme between diagram and prose
- Step badges are 34px oat circles with mono numerals; the "hot" step gets a clay-tinted version with matching ring
- Source code lives inside `<details>` per step, so the walkthrough reads as prose unless you want to verify
- JS keeps only one `<details.snippet>` open at a time — keeps the page scannable, prevents long scrolls
- Sticky right sidebar acts as a permanent index of file paths while reading prose

## Interactivity (if any)

Small JS: when any `details.snippet` is toggled open, closes all the others. About 10 lines, vanilla.

## Pitfalls

- The SVG diagram and the numbered steps must agree — same boxes, same hot element. Don't draw one and write the other.
- Don't expand all snippets by default; the page is supposed to read as prose first.
- Sidebar paths must be real (and clickable in a real codebase context); aspirational lists feel hollow.

## Mirrors / siblings

- `13` (flowchart-diagram) is pure diagram without walkthrough prose.
- `03` (code-review-pr) judges changed code; this explains existing code.
