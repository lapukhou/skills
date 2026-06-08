---
name: concept-to-ux-spec
description: Writes a terse, spec-style iOS MVP UX spec from a product concept.md (or CONCEPT.md) file, organized around Jesse James Garrett's Elements of User Experience planes (Scope, Structure, Skeleton, Surface). Output is saved as UX.md as a sibling to the input concept. Use whenever the user asks to write a UX spec, PRD, product requirements doc, MVP spec, iOS product spec, or turn a concept into a build-ready spec — even phrases like "spec this out", "draft a PRD for X", "turn this concept.md into a spec", or "write an iOS MVP spec from this". Covers core mechanics, core flows, core views, core view states, information architecture, and UX. Explicitly excludes technical requirements, onboarding flows, monetization, metrics, user acquisition, and marketing.
---

# Concept → UX Spec

Translate a product concept document into a terse, build-ready iOS MVP UX spec. The spec is for designers and engineers scoping the first shippable version — it answers *what the app does and how it's laid out*, not *how it's built, sold, or promoted*. It deliberately omits the business document around the product (metrics, monetization, acquisition) and specifies the steady-state user experience itself.

## Framing: Garrett's planes

Jesse James Garrett's *The Elements of User Experience* describes five planes from abstract to concrete:

1. Strategy — user needs + product objectives *(assumed handled by concept.md upstream — do not include)*
2. Scope — functional specs + content requirements
3. Structure — interaction design + information architecture
4. Skeleton — interface, navigation, and information design
5. Surface — visual / sensory design

This UX spec covers planes 2–5. The concept.md upstream covers plane 1; do not re-litigate it.

## Input

A concept.md file — path provided by the user. Typical sections include: Pitch, Strategic Positioning, Outcome Coverage, Core Mechanisms, Core Loop, Key Screens, Emotional Design Direction, Motivation Design, "What This Concept Does NOT Do". Section names may vary — read the whole file and infer.

Read the concept.md in full before writing anything. If a load-bearing input is genuinely missing (no mechanics at all, no screens described), ask the user before proceeding rather than inventing content.

## Output

A single file: `UX.md`, written as a sibling to the input concept.md. No other files, no directories.

If the user provides an explicit output path (e.g., during testing), respect it. Otherwise, default to the sibling location.

## Next step (downstream): the design system

The natural next step after `UX.md` is the `ios-design-md` skill, which produces a `DESIGN.md` (normative design tokens — colors, typography, spacing, dark mode, motion, haptics). Feed it this spec's **Surface** plane (Visual Tone, iOS Platform Conventions, Copy Voice, Motion & Feedback) plus the concept's Emotional Design Direction as the brand/brief input.

Mind the altitude boundary, and do not cross it:
- **`UX.md` (this skill)** states visual intent *qualitatively* — "dark by default", "monochrome except the amber drift signal", "`.soft` haptic on the off-ramp". No hex codes, no point sizes, no type scales.
- **`DESIGN.md` (`ios-design-md`)** turns that intent into *normative token values*. It owns the concrete numbers.

Keep Surface qualitative so the two artifacts stay complementary rather than contradictory. `ios-design-md` is a per-product design system (run once for the chosen concept), not a per-screen or per-concept artifact.

## Scope boundaries

Include:
- Core mechanics as functional feature specs
- Core flows — happy path plus 1–3 key alternates per flow, step-by-step
- View inventory, per-view component spec, view states
- Information architecture — navigation map, hierarchy, content model
- Interaction rules and system responses
- Visual / aesthetic tone (qualitative, not pixel-level)
- iOS platform conventions that the mechanics depend on (SF Symbols, haptics, system gestures, Dark Mode, Focus, Screen Time / DeviceActivity, App Intents, etc.)

Exclude — even if heavily present in the concept.md:
- **Technical requirements**: no APIs, data schemas, architecture, performance targets, device matrix, build configuration.
- **Onboarding**: no first-run tutorial section. Permission grants appear only as preconditions inside the relevant flow, never as their own screen spec.
- **Monetization**: no pricing, no paywalls, no free/paid boundary, no tier names.
- **Metrics / KPIs**: no success measures, no analytics events, no north-star.
- **Acquisition / marketing / ASO**: nothing at all.
- **Launch / rollout plans**: nothing at all.

These exclusions are deliberate. The UX spec is scoped to the *steady-state product experience* — what an already-engaged user encounters — not the funnel that got them there or the business around it. If the concept devotes a whole screen to onboarding (most do), translate only its *structural* consequence (e.g., "feature requires accessibility-service permission; blocked state shown until granted") and drop the rest.

## Process

1. Read the input concept.md in full.
2. Note the concept name, one-line pitch, and core job (from frontmatter or Pitch).
3. Extract: mechanics, flows, views/screens, emotional/aesthetic direction, functional exclusions.
4. Map each input into Garrett's planes using the translation table in `references/ux-spec-template.md`.
5. Write `UX.md` following the structure in `references/ux-spec-template.md`. Read that file before drafting.
6. Verify against the final checklist below.

Prefer a single-pass draft. Do not enter a revise-critique-revise loop with yourself; the output is a spec, not an essay.

## Writing rules

This is a spec. It is read by designers and engineers under time pressure, not by executives deciding whether to fund. Keep it terse.

- Tables and bullets dominate. Paragraphs are rare and never longer than three lines.
- Every bullet is one concrete assertion. Avoid "might", "could consider", "potentially", "we should think about".
- No marketing language: avoid *delightful, magical, seamless, beautiful, intuitive, elegant, effortless*. If a word would feel at home in an App Store listing, it does not belong here.
- **Named components.** Every button, bar, card, sheet, gesture gets a Capitalized Noun (`Drift Meter`, `Off-Ramp Gesture`, `Replay Timeline`). Reuse names identically across sections so a reader can grep the doc.
- **iOS platform defaults.** Do not respec what iOS gives you for free. Write "standard share sheet" or "system Date Picker", not a custom equivalent.
- **One voice per section type.** Functional feature specs use imperative / present tense ("Drift Meter is visible whenever a monitored app is foregrounded post-bedtime"). Flow steps use arrow-notation ("User long-presses screen edge → feed audio fades to 0 over 400ms → Off-Ramp view pushes"). View component lists use noun phrases.
- **Reference the concept for justification, not the spec.** The concept explains *why*; the UX spec explains *what it does and how it behaves*. If a line in the spec starts with "because users…", delete it.
- **Every view enumerates its states.** At minimum: default, loading (if async data), empty (if data-dependent), error, permission-denied (if permission-gated). Add concept-specific states where the mechanics imply them (e.g., "past bedtime but no monitored app open", "bedtime not yet configured").
- **Every flow is a numbered step list with arrow notation.** If a flow branches, nest the branches with letters (`3a`, `3b`). End every flow with an explicit terminal state.
- **Assumptions up top.** If a section requires a judgment call not made in the concept, state the assumption in one line before the table/list, prefixed `Assumption:`.
- **No TODOs in the shipped spec.** Unresolved items go in `Open Questions` at the end, or the section is not written.

## Template and translation map

Read `references/ux-spec-template.md` before writing. It contains:
- The exact top-level section order and headers
- Sub-section structure with concrete examples
- The translation table that maps concept.md sections to UX spec destinations

## Final checklist

Before declaring the UX spec done, verify:

- [ ] `UX.md` exists at the correct location (sibling of input concept.md, unless an override path was specified)
- [ ] Top-level sections, in order: `Overview`, `Scope`, `Structure`, `Skeleton`, `Surface`, `Out of Scope`, and optionally `Open Questions`
- [ ] No Strategy section. No Onboarding / Metrics / Monetization / Acquisition / Technical Requirements sections anywhere
- [ ] Every view in Skeleton enumerates at least a Default state and one other relevant state
- [ ] Every flow in Structure is a numbered step list with explicit start and end
- [ ] Information Architecture section includes a navigation map (indented outline or tree)
- [ ] Feature List in Scope has one row per core mechanic from the concept
- [ ] Out of Scope contains the functional exclusions from the concept's "What This Concept Does NOT Do"
- [ ] No TODO / TBD / placeholder text, no em-dashed hedges like "— though this could change"
- [ ] No marketing adjectives (*delightful, magical, seamless*)
