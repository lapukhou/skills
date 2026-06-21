# Input → screen plan

Whatever the input — a one-line idea, a paragraph, a concept brief, a screenshot — you author a minimal plan yourself, just enough to design from. Resist the urge to write a PRD; this is a 10-minute sketch. (If the input already **is** a `UX.md` / PRD, don't re-derive — read it via `spec-extraction.md` and build from its View Inventory, Flows, and Surface.)

## Pull three anchors from the input

Everything downstream hangs on these. If the input doesn't give them, infer the most likely answer and state your assumption (or ask if it's load-bearing):

- **Core job** — the single most important thing the user is trying to accomplish. One sentence. Every screen must serve it.
- **Primary user** — who they are, in concrete terms. Drives sample data and tone (a chronic snoozer writes different intention text than a triathlon coach).
- **Tone** — the mood in 2–3 adjectives (calm/clinical/playful/serious). Maps to dark vs. bright screens and to copy register.

## Derive the visual tone

- **Time-of-day / mood → color mode.** Evening, focus, sleep, "calm" → dark screens. Morning, fitness, productivity, "bright" → light screens (add class `light` to the `.screen` so the painted status bar flips dark).
- **One accent color**, and name what it's reserved for (the primary number, the primary CTA, the commitment indicator). Don't let it touch every surface.
- **Texture rules**: flat fills, no gradients, no interior shadows, [Lucide](https://lucide.dev) SVG glyphs (inlined, no CDN). Keep it restrained.

Pick concrete hex values consistent with the tone and write them as the CSS custom properties at the top of the file.

## Derive views, components, and states

Decompose the core job into the **smallest set of screens** that lets a user do it end to end — usually 4–8. For each view note:

- **Components** — the top-to-bottom layout (nav, hero/identity, primary content, CTA).
- **States** — the variants worth showing: `default`, `empty` (first run / no data), `loading`, `error` / `permission-missing`, `success` / `completed`, `active` (a toggle on, a step selected). Be generous — for the **board** each meaningful state becomes its own frame (showing states side by side is its whole point); for the **prototype** the states tell you which screens the flow needs to move between.

Don't invent scope the input doesn't imply — no onboarding, settings, social, paywall, or account screens unless it calls for them. When a board feels thin, add more *states* of the core views before adding new views.

## Derive the flow(s) and navigation structure

- Order the views the way a user moves through them — that order becomes the left-to-right board layout (and the prototype's flow).
- Decide the structural pattern (tab bar / single navigation stack / a modal creation flow) — pick the iOS-idiomatic choice for an app whose core job is what you identified, and keep push-vs-present, large-title-vs-inline, and CTA/search placement consistent across the views.

## Sample data

Real-sounding, consistent across every frame (same name, same wake time, same target). No Lorem Ipsum, no "John Smith / 123 Main St." The data should sound like the primary user actually produced it.
