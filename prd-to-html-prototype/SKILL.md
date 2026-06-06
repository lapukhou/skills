---
name: prd-to-html-prototype
description: Turns an iOS MVP UX spec / PRD (Garrett's UX-planes format, typically the UX.md produced by the concept-to-ux-spec skill) into a single self-contained, clickable HTML prototype saved as prototype.html next to the spec. Use this whenever the user asks to "prototype this PRD", "turn UX.md (or prd.md) into an HTML prototype", "build a clickable prototype of this spec", "make a mobile mockup from the spec", "prototype the views", "I want to tap through this spec before we build it", or similar — even when they don't explicitly say "HTML". The output is iPhone-sized (full-bleed on phone, 390×844 device-framed on desktop), pin-to-home-screen ready, follows the spec's visual tone and copy voice verbatim, and lets a designer/PM click through a concept before Swift implementation begins. The natural next step in the concept → UX spec → prototype → build pipeline that starts with discovery and concept-to-ux-spec.
---

# PRD → HTML Prototype

Generate a single self-contained, clickable HTML prototype from an iOS MVP PRD so stakeholders can tap through a concept before Swift implementation begins.

## When this skill fits

The user has a UX spec / PRD file (usually `UX.md`, typically produced by the `concept-to-ux-spec` skill) and wants to see it come alive. They're not asking for a Figma mockup or a design exploration — they want a real, clickable HTML file that approximates the iPhone experience, honours the PRD's visual tone, and can even be pinned to the home screen on a real device.

Strong signal: the input PRD follows Garrett's UX-planes structure — Overview, Scope (Feature List + Content Model), Structure (IA + Core Flows + Interaction Rules + State Logic), Skeleton (View Inventory + Per-View Spec + Navigation Design), Surface (Visual Tone + iOS Platform Conventions + Copy Voice + Motion & Feedback). That structure is what the skill extracts from.

## Output contract

One file: `prototype.html`, written as a sibling of the input PRD. Self-contained — no CDN, no build step, no external image files. All icons as inline SVG data URLs.

On a phone viewport: full-bleed, honours `env(safe-area-inset-*)`, no page chrome.
On desktop (≥700px): centered inside a 390×844 device frame, 44px border-radius, soft shadow against a dark backdrop.

## Workflow

### 1. Read the PRD end-to-end

Do not skim. The PRD is the source of truth for both *what* to build (Scope/Skeleton) and *how it should feel* (Surface). Every design decision you make that isn't in `references/baseline-rules.md` should be traceable to a specific PRD section.

### 2. Confirm which views to build

The PRD's "View Inventory" table lists every view (V1, V2, ...). Ask the user which views to include. Default, if they just say "build it": pick 3–5 of the most load-bearing views — typically Home, the primary creation/action flow, and 1–2 surfaces that show outcome or history. Skip full-screen covers that are only meaningful at runtime (e.g., camera captures, alarm overlays firing in the OS) unless the user asks for them specifically.

Also ask whether to implement natural navigation between the chosen views (the entry/exit routes named in each Per-View Spec) or only a top-level "demo menu" that jumps between them. Default to natural navigation — it's more honest about the experience.

### 3. Extract visual tone → palette + layout decisions

From the PRD's `Surface > Visual Tone` section, pull:

- **Time-of-day orientation**: evening surfaces usually map to a dark background; morning surfaces to a bright one. If the PRD explicitly says "dark" or "bright", honour that regardless of system preference.
- **Accent color**: the PRD names what the accent is reserved for (e.g., "the mission target and the Verified Wake identity line"). Respect that — do not splash the accent onto every surface. Typical restraint: one number/identifier, one primary CTA, one progress indicator.
- **Texture rules**: phrases like "no gradients, no drop shadows, no springy motion" → implement flat colors, flat borders, linear transitions. The desktop device frame's shadow is the only shadow allowed.

Pick concrete hex values only if the PRD gives them. Otherwise, propose a palette consistent with the tone descriptors and write the exact values as CSS custom properties at the top of the file, so they're easy to revise.

### 4. Extract copy voice → every visible string

From `Surface > Copy Voice`, lift the rules and apply to every string in the prototype: button labels, placeholders, step titles, empty-state messages, error messages. Common constraints:

- Person and tense ("second-person, present-tense" vs. first-person vs. noun-led)
- Register (calm vs. imperative vs. marketing)
- Forbidden vocabulary (e.g., no shame language, no exclamation points)
- Preferred metaphor family (e.g., "contract"/"seal" over "lock"/"force")

If the `Copy Voice` section lists example strings, copy them verbatim into the matching view. Never invent copy that contradicts a stated rule.

### 5. For each selected view, follow its Per-View Spec as a build checklist

Every Per-View Spec in the PRD has the same shape: Purpose, Entry, Components, States, Interactions, Navigation, Information design. Use it literally:

- **Components** is the layout order, top to bottom. Don't rearrange.
- **States** lists variants (default, empty, error, sealed, permission-missing, …). Always implement `default`. If a second state is cheap to show via a toggle, show it. If not, note it in the closing summary as omitted.
- **Interactions** lists what each tap does. Wire those up; skip ones that require runtime iOS APIs (camera, sensors, haptics) — but leave the visible affordance so the flow reads correctly.
- **Navigation** tells you what pushes/covers what — use it to wire the router (see §7).

### 6. Honour the baseline rules (non-negotiable)

See `references/baseline-rules.md`. These are the rules that separate "looks like a real iOS app pinned to the home screen" from "looks like a web mockup" — required `<head>` tags, safe-area insets, the desktop device frame, no fake chrome, 44px hit targets. Skip or modify these and the prototype will look amateur on a real iPhone.

The fastest path to compliance: start from `assets/shell.html`, which has the boilerplate baked in, and fill in the view content.

### 7. Implement navigation

Keep navigation state in a handful of JS variables, not a framework. This is a prototype, not a product — 200 lines of vanilla JS beats pulling in React for switching between 4 screens.

- **Push transitions** (the PRD's standard `NavigationStack` pushes): a 220ms slide-from-right + fade. All views are absolutely positioned inside `#app`; activate one by toggling an `active` class.
- **fullScreenCover** presentations in the PRD (alarm overlays, sealed-state screens, verified-wake moments): present with **no animation**, per typical iOS alarm/overlay conventions and the PRD's motion rules. Mark the view with a `cover` class so the CSS can suppress the transition.
- **Back** reverses the push.

### 8. Write the file and report

Write `prototype.html` as a sibling of the input PRD. Then in the reply to the user, summarize:

- Which views were implemented, and which of their states were rendered
- Which views were intentionally omitted and why
- Any PRD ambiguities you resolved with a judgment call — so the user can audit your calls
- Anything that would be trivial to add in a second pass (e.g., "Verified Wake only shows the default path; the re-challenge banner state is 5 more minutes of work")

Keep the summary under 15 bullets — if you have to say more, the prototype probably did too much.

## Reference material

Read these files only when you need them — they aren't free to pull into context.

- `references/baseline-rules.md` — the non-negotiable rules (meta tags, safe-area, desktop frame, no fake chrome, 44px hit targets). Read this before writing any HTML. ~80 lines.
- `references/prd-extraction.md` — cheat sheet mapping each PRD section to prototype decisions. Read when you're unsure how a particular PRD section should influence the build. ~60 lines.
- `references/example.html` — a real prototype built with this skill, covering Home + a 5-step creation flow + two history surfaces. Consult when you need a concrete pattern (how the device-frame media query looks, how step transitions are driven, how to restrain the accent). ~600 lines — expensive; only open when a specific question sends you there.
- `references/example-prd.md` — the PRD that produced `example.html`. Useful side-by-side with the example to see how a specific PRD phrase became a specific UI choice.
- `assets/shell.html` — a minimal boilerplate HTML with the baseline rules baked in: meta tags, CSS reset, device frame, empty `#app`, a trivial view router. Start from this unless you have a reason not to. ~130 lines.

## What to avoid

These are the shortcuts that make prototypes feel fake:

- **Drawing an iOS status bar** inside your frame. The real one composites on top when pinned — a painted one looks doubled.
- **Emoji as decoration.** PRDs that care about tone almost always forbid them. Even when a PRD is silent on emoji, prefer SF-symbol-style inline SVG glyphs.
- **Gradient backgrounds** "for depth". PRDs that care about tone explicitly call these out.
- **Cards with a left-border accent stripe.** This is an AI-design tell and rarely appears in shipping iOS apps.
- **Using the accent color on every surface** because it pops. The PRD reserves the accent for a reason; respect the restraint.
- **Adding marketing or onboarding content** that isn't in the Scope. If the feature list doesn't include onboarding, don't add it — ask first.
- **Routing that doesn't match the Per-View Spec's Navigation.** If V5 only flows to V6 on success, don't add a back button to V5 just because it's convenient for debugging.
- **Reading `references/example.html` by default.** It's ~600 lines. Only open it when you hit a specific question the shell doesn't answer.
