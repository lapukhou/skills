---
name: concept-to-ux-spec
description: Writes a terse, spec-style, platform-agnostic mobile MVP UX spec from a product concept.md (or CONCEPT.md) file, organized around Jesse James Garrett's Elements of User Experience planes (Scope, Structure, Skeleton, Surface). The spec names NO technologies or platform APIs — its only platform assumption is "mobile"; platform specifics (OS, APIs, icon libraries, haptic types) enter downstream in DESIGN.md via the ios-design-md skill. Output is saved as UX.md as a sibling to the input concept. Use whenever the user asks to write a UX spec, PRD, product requirements doc, MVP spec, mobile or iOS product spec, or turn a concept into a build-ready spec — even phrases like "spec this out", "draft a PRD for X", "turn this concept.md into a spec", or "write an iOS MVP spec from this" (the output will still be platform-agnostic). Covers core mechanics, core flows, core views, core view states, information architecture, and UX. Explicitly excludes technical requirements, platform/API choices, onboarding flows, monetization, metrics, user acquisition, and marketing.
---

# Concept → UX Spec

Translate a product concept document into a terse, build-ready mobile MVP UX spec. The spec is for designers and engineers scoping the first shippable version — it answers *what the app does and how it's laid out*, not *how it's built, sold, or promoted*. It deliberately omits the business document around the product (metrics, monetization, acquisition) and specifies the steady-state user experience itself.

The spec is **platform-agnostic**: the only platform assumption is "mobile". It never names an OS, API, framework, icon library, or haptic type — platform choices are made downstream in `DESIGN.md`. System-level needs are stated as abstract capabilities; system features by their generic names (do-not-disturb, system text scaling, screen reader).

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

**Unattended mode** (running as a pipeline subagent or otherwise without a user to ask): never ask. Make the most reasonable assumption, prefix it with `Assumption:` where it lands in the spec, and list anything genuinely unresolvable under `Open Questions`. Only abort if the input file itself is missing or empty.

## Output

A single file: `UX.md`, written as a sibling to the input concept.md. No other files, no directories.

If the user provides an explicit output path (e.g., during testing), respect it. Otherwise, default to the sibling location.

## Next step (downstream): the design system

The natural next step after `UX.md` is the `ios-design-md` skill, which produces a `DESIGN.md` (normative design tokens — colors, typography, spacing, dark mode, motion, haptics). Feed it this spec's **Surface** plane (Visual Tone, System Integration, Copy Voice, Motion & Feedback) plus the concept's Emotional Design Direction as the brand/brief input.

The boundary between the two artifacts is two-fold. Do not cross it:
- **Qualitative vs normative**: `UX.md` states visual intent *qualitatively* — "dark by default", "monochrome except the amber drift signal", "a soft tap on the off-ramp", motion as instant/fast/standard/slow tiers. No hex codes, no point sizes, no type scales, no transition durations. `DESIGN.md` turns that intent into *normative token values* — it owns the concrete numbers.
- **Tech-free vs platform-specific**: `UX.md` assumes only "mobile" and names no OS, API, framework, icon library, or haptic type. `DESIGN.md` is where the platform enters — it maps the spec's abstract capabilities, feedback moments, and motion tiers onto concrete platform APIs and values.

One exception on numbers: a duration that IS the mechanic (a breath cadence, a long-press threshold) belongs in `UX.md`; a duration that styles a transition belongs in `DESIGN.md`.

Keep Surface qualitative and tech-free so the two artifacts stay complementary rather than contradictory. `ios-design-md` is a per-product design system (run once for the chosen concept), not a per-screen or per-concept artifact.

## Scope boundaries

Include:
- Core mechanics as functional feature specs
- Core flows — happy path plus 1–3 key alternates per flow, step-by-step
- View inventory, per-view component spec, view states
- Information architecture — navigation map, hierarchy, content model
- Interaction rules and system responses
- Visual / aesthetic tone (qualitative, not pixel-level)
- System capability preconditions, stated abstractly and tech-free (e.g., "requires system permission to observe usage of user-selected apps", "respects do-not-disturb", "screen reader announces X") — never named platform APIs or frameworks

Exclude — even if heavily present in the concept.md:
- **Technical requirements**: no APIs, data schemas, architecture, performance targets, device matrix, build configuration.
- **Platform technologies**: no OS names beyond "mobile", no platform APIs, frameworks, icon libraries, named haptic types, or OS version numbers. Platform specifics enter downstream in `DESIGN.md`. If the concept names a platform API, translate it into the abstract capability it provides.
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
- **System defaults.** Do not respec what a mobile platform gives you for free. Write "standard system share sheet" or "system date picker", not a custom equivalent — and never the platform component or API name.
- **Timing numbers belong to mechanics only.** A duration may appear when it IS the mechanic (a 4s/6s breath cadence, a 10s long-press-to-dismiss, a friction schedule). Stylistic transition timing (fades, slides, crossfades) is stated as a tier — instant / fast / standard / slow — and gets its concrete values in `DESIGN.md`.
- **One voice per section type.** Functional feature specs use imperative / present tense ("Drift Meter is visible whenever a monitored app is foregrounded post-bedtime"). Flow steps use arrow-notation ("User long-presses screen edge → feed audio fades out → Off-Ramp view pushes"). View component lists use noun phrases.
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
- [ ] No technology names anywhere: grep the spec for OS names (iOS, Android), framework/API names, icon-library names, haptic type identifiers, and OS version numbers — the only platform word allowed is "mobile". System needs are stated as abstract capabilities
- [ ] No concrete transition durations in Surface — stylistic motion uses the instant/fast/standard/slow tiers; only mechanic timings carry numbers
