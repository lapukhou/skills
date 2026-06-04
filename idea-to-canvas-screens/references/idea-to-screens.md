# Idea → screen plan

There is no PRD here. You author a minimal plan yourself from a free-form idea — just enough to design a board, not a full spec. Resist the urge to write a PRD; this is a 10-minute sketch that the mandatory apple-hig-expert pass then sharpens.

## Pull three anchors from the idea

Everything downstream hangs on these. If the idea doesn't give them, infer the most likely answer and state your assumption (or ask if it's load-bearing):

- **Core job** — the single most important thing the user is trying to accomplish. One sentence. Every screen must serve it.
- **Primary user** — who they are, in concrete terms. Drives sample data and tone (a chronic snoozer writes different intention text than a triathlon coach).
- **Tone** — the mood in 2–3 adjectives (calm/clinical/playful/serious). Maps to dark vs. bright screens and to copy register.

## Derive the visual tone

- **Time-of-day / mood → color mode.** Evening, focus, sleep, "calm" → dark screens. Morning, fitness, productivity, "bright" → light screens (add class `light` to the `.screen` so the painted status bar flips dark).
- **One accent color**, and name what it's reserved for (the primary number, the primary CTA, the commitment indicator). Don't let it touch every surface.
- **Texture rules**: flat fills, no gradients, no interior shadows, SF-symbol-style SVG glyphs. Same restraint as the prototype skill.

Pick concrete hex values consistent with the tone and write them as the CSS custom properties at the top of the file.

## Derive views, components, and states

Decompose the core job into the **smallest set of screens** that lets a user do it end to end — usually 4–8. For each view note:

- **Components** — the top-to-bottom layout (nav, hero/identity, primary content, CTA).
- **States** — the variants worth showing. This is the board's reason to exist, so be generous: `default`, `empty` (first run / no data), `loading`, `error` / `permission-missing`, `success` / `completed`, `active` (a toggle on, a step selected). Each meaningful state becomes its own frame.

Don't invent scope the idea doesn't imply — no onboarding, settings, social, paywall, or account screens unless the idea calls for them. When the board feels thin, add more *states* of the core views before adding new views.

## Derive the flow(s) and navigation structure

- Order the views the way a user moves through them — that order becomes the left-to-right layout and the `connect()` arrows.
- Decide the structural pattern (tab bar / single navigation stack / a modal creation flow). **Hold this loosely** — it's exactly what the apple-hig-expert pass exists to validate or correct.

## Sample data

Real-sounding, consistent across every frame (same name, same wake time, same target). No Lorem Ipsum, no "John Smith / 123 Main St." The data should sound like the primary user actually produced it.

## How to frame the apple-hig-expert review (step 3, mandatory)

Hand it the plan, not the idea, and ask pointed questions rather than "review this":

- "Is a [tab bar / nav stack / sheet] the right top-level structure for an app whose core job is X?"
- "On the [creation] view I planned a [segmented control / picker / list] — is that the iOS-idiomatic control, or is there a better one?"
- "Should the [commit / delete / dismiss] action be a button, a swipe, or a confirmation? Destructive treatment?"
- "Large-title or inline nav title on the root? Where do search and the primary CTA belong?"
- "Which of my states (empty / error / permission) should be a modal or a separate surface vs. inline?"

Capture its answers **with citations**, revise the plan, and keep the 3–6 load-bearing decisions to report. That revised plan — not your first draft — is what you build.
