---
id: 09
slug: slide-deck
source: 09-slide-deck.html
title: Keyboard-navigable slide deck
category: Decks
density: low
interactivity: full-app
triggers: slide deck, presentation, slides, arrow keys navigation, friday demo, status presentation, deck, full screen slides, scroll snap slides
---

# Keyboard-navigable slide deck

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/09-slide-deck.html`

## When to reach for this

User says something like:
- "Turn this status into a slide deck I can present Friday."
- "Build me a 6-slide presentation, arrow-key navigable."
- "Make this a deck — title, shipped, in progress, metrics, decision needed, next."

## Page

- Max-width per slide-inner: 780px (slide itself is 100vw × 100vh)
- Padding: 8vh top/bottom, 6vw sides per slide
- Body width vibe: one slide per viewport, vertical scroll-snap

## Section order

1. `section.slide.title-slide` — small SVG ornament (crosshair-in-circle), large serif H1 with line break, subtitle, byline row ("Friday demo · 6 slides · ~4 min")
2. `section.slide` — Shipped this week: mono eyebrow, H2, `ul.ship-list` with dot + title + desc + reference (#PR)
3. `section.slide` — In progress: eyebrow, H2, `ul.prog-list` with title/percent header, mini progress-track bar, prose note
4. `section.slide` — Metrics: eyebrow, H2, `.metrics` grid of `.metric` (label, big value with smaller unit, delta), plus a tiny SVG sparkline with caption
5. `section.slide.invert` — Decision needed: INVERTED slate background, decision-card with question + context, two `.chip` options with one `.lean` marker
6. `section.slide` — Next week: eyebrow, H2, `ul.next-list`, footnote close
7. `#counter` — fixed-position page counter ("3 / 6")

## Distinctive design moves

- Full-bleed slide = `100vw × 100vh` with CSS `scroll-snap-type: y mandatory` + `scroll-snap-stop: always` — feels like a deck, not a long page
- ONE inverted slide (decision-needed) breaks the rhythm and draws the eye to the actual ask
- Title slide gets a small hand-drawn SVG ornament; other slides do not — anchors the front cover
- Slide counter is a fixed-position pill, not in the slide flow — survives scroll-snapping
- Headlines use `clamp(40px, 6vw, 64px)` so they read big on a projector AND on a laptop preview

## Interactivity (if any)

JS (~25 lines): Arrow keys / Space / PgDown advance, Arrow up / PgUp go back, smooth scrollIntoView. IntersectionObserver updates the counter. Vanilla.

## Pitfalls

- Don't pack 4 bullets per slide. The format works because each slide says one thing.
- The inverted slide must be the ASK, not a metric. Inversion = "look here, decide".
- Don't add page-flip animations; scroll-snap is the animation.

## Mirrors / siblings

- `11` (status-report) is the same content as a single long page; `09` is the deck-on-projector version.
