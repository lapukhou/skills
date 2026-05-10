---
id: 07
slug: prototype-animation
source: 07-prototype-animation.html
title: Micro-interaction animation sandbox
category: Prototyping
density: medium
interactivity: full-app
triggers: animation prototype, micro interaction, easing demo, motion sandbox, css animation, transition timing, keyframe demo, click to play, confetti
---

# Micro-interaction animation sandbox

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/07-prototype-animation.html`

## When to reach for this

User says something like:
- "Prototype the task-complete animation so I can feel it."
- "Show me linear vs ease-out vs spring on this micro-interaction."
- "Build an animation sandbox I can click to replay."

## Page

- Max-width: 1080px
- Padding: 48px top / 32px sides / 64px bottom
- Body width vibe: bench layout — stage on the left, easing panel on the right

## Section order

1. `header` — mono eyebrow ("Birchline / prototype / micro-interaction"), serif H1, short sub explaining the interaction in one sentence ("click to play; click again to reset")
2. `.bench` — two-column grid:
   - `.stage` (1fr, 360px tall) — white panel containing the live animated element + a centered "click to toggle" hint at the bottom
   - `aside.panel` (240px) — "Easing" heading + 3 buttons (Linear / Ease-out / Spring), each showing the cubic-bezier as inline mono code, active state highlighted
3. `section.timeline` — "Keyframes" row of labeled time chips (`fill 0ms`, `check 80ms`, `strike 120ms`, `confetti 200ms`, `collapse 600ms`)
4. `section.snippet` — "Copy-paste CSS" — dark code block with the actual animation CSS using highlighted tokens

## Distinctive design moves

- The active interaction is the *only* thing on the stage — empty space deliberately frames it
- Easing panel swaps `--ease` on `:root` at runtime, so EVERY transition on the page picks up the new curve
- Each easing button shows the function name in serif AND the raw `cubic-bezier(...)` in mono code beneath — designer-friendly + developer-friendly
- A "keyframes timeline" between stage and code visualizes the sequence as labeled time chips on a horizontal track — bridges feel to math
- Code block at the bottom is *the exact* CSS driving the demo, copy-pasteable — the page is its own source

## Interactivity (if any)

JS: click on `#task` toggles `.done` class. Easing buttons set `--ease` CSS variable on document root and toggle `.active` styling. About 15 lines, vanilla.

## Pitfalls

- The keyframes panel times must MATCH the actual transitions in CSS. Don't fake them.
- Don't add a "play" button — the interaction IS the trigger.
- The copy-paste CSS at the bottom must be real, not pseudo-code. Page integrity depends on it.

## Mirrors / siblings

- `08` is the *interaction* sibling (drag/drop, native events); this is the *animation* sibling (timing/easing).
