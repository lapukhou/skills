---
id: 08
slug: prototype-interaction
source: 08-prototype-interaction.html
title: Clickable interaction prototype (drag-to-reorder)
category: Prototyping
density: medium
interactivity: full-app
triggers: clickable prototype, drag and drop, drag to reorder, sidebar reorder, native dnd, interaction prototype, feel it before building, throwaway prototype
---

# Clickable interaction prototype (drag-to-reorder)

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/08-prototype-interaction.html`

## When to reach for this

User says something like:
- "Prototype the sidebar drag-to-reorder before I port it to React."
- "I want to feel this gesture before we build it."
- "Give me a throwaway HTML prototype with native drag and drop."

## Page

- Max-width: 1040px
- Padding: 48px top / 32px sides / 64px bottom
- Body width vibe: 300px-component-mock on the left, design rationale on the right

## Section order

1. `header` — mono eyebrow ("Birchline / prototype / interaction"), serif H1, short sub stating the goal and which native APIs are used (`dragstart / dragover / drop`, no libraries)
2. `.bench` — two-column grid:
   - left column: `nav.sidebar` with `.sidebar-title` and `<ul.list>` of `.item` rows (grip dots + label + count). Includes an absolutely-positioned `.indicator` line for drop position. Footnote below: "Order persists in the DOM only — refresh to reset."
   - right column: `section.notes` "What you're feeling" — bulleted design rationale, then `section.questions` "Open questions" — numbered list of decisions left for the reviewer

## Distinctive design moves

- The prototype renders the ACTUAL component (not a sketch) at real size — designed to feel like it would in-product
- Drop indicator is a colored 1.5px line absolutely positioned in the list, animated to snap to the nearest gap at row midpoint — not raw cursor Y
- Dragging item stays in the list at 35% opacity with `transform: rotate(2deg)` — reads as "lifted," preserves spatial context
- Grip dots are six tiny `<i>` blocks in a `.grip` span; they darken on row hover to teach the gesture without a tiny hit target
- "Open questions" section explicitly invites pushback — the prototype is honest about what was skipped (auto-scroll, drop animation, keyboard path)

## Interactivity (if any)

Vanilla JS, ~40 lines: native `dragstart` / `dragover` / `drop` / `dragleave` / `dragend`. Computes `dropBefore` by comparing `clientY` against each sibling's midpoint, positions the indicator absolutely.

## Pitfalls

- Native HTML5 DnD APIs require `e.preventDefault()` in `dragover` AND `drop` — easy to forget; without it nothing works.
- Use `effectAllowed = 'move'` and call `setData()` for cross-browser compatibility.
- Keep the rationale prose on the right column — without it, a stakeholder thinks the design questions are settled.

## Mirrors / siblings

- `07` is the animation sibling (timing, easing curves); this is the gesture sibling.
- `18` (triage board) is a fuller-app DnD example; this is one focused gesture.
