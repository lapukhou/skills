---
name: ios-design-md
description: >-
  Generate an iOS-flavored DESIGN.md — the foundational design system a team sets
  up BEFORE building screens: machine-readable design tokens (YAML front matter)
  plus design rationale (prose) that lock in colors, typography, spacing, dark
  mode, and Dynamic Type as one source of truth, tailored to native iOS (semantic
  system colors, SF Symbols, Liquid Glass / materials, points & safe-area layout,
  continuous corners, motion & haptics, accessibility). Use this skill WHENEVER
  the user wants to create, set up, define, establish, kick off, or document a
  design system, design tokens, style guide, design language, visual identity, or
  "look and feel" for an iOS / iPhone / iPadOS / SwiftUI app — even when phrased
  casually or without saying "DESIGN.md" by name (e.g. "set up design tokens so
  the team stops eyeballing colors", "make a style guide with colors, fonts,
  spacing, dark mode", "turn this brand/screenshot into a design system", "establish our
  app's design language before we build screens"). It runs a mandatory live check
  of current SwiftUI capabilities (Liquid Glass, tab bars, toolbars, buttons,
  search, presentations, lists) against Apple's docs first, so the output reflects
  the CURRENT API surface rather than stale knowledge. Do NOT use it to write
  SwiftUI screens or generate .xcassets/code (downstream implementation), to
  review or critique an existing UI against Apple's HIG, to mock up or prototype
  actual screens, or to build a web or Android design system.
---

# iOS DESIGN.md generator

Produce a single `DESIGN.md` for an iOS product: YAML token front matter + prose
sections, in the dialect defined by the `@google/design.md` format but mapped
onto native iOS concepts. The tokens are the normative values; the prose explains
*why* they exist and *how* to apply them.

This skill emits **only the DESIGN.md** — not Swift, not an Asset Catalog. Code
generation is a separate downstream concern (contract **G4**).

## The contract is the authority

Everything this skill must guarantee is enumerated in
`references/contract-checklist.md`. Read it before generating — it is the single
source of truth, used in three roles: the output's self-validation, the eval
rubric, and this skill's authoring contract. Each procedure step below cites the
checklist item IDs it satisfies, e.g. (B1–B6). When in doubt, the checklist wins.

`references/design-md-template.md` is a complete, lint-clean reference output.
Mirror its structure and field conventions — but treat it as a *style reference*,
not a template to copy verbatim. The palette, typography, voice, and components
must reflect the user's actual brand/brief, not the reference's (contract **F1**).

## Procedure

Follow these steps in order. Step 1 is blocking and comes first — do not emit any
tokens before the Liquid Glass snapshot exists.

### 1. SwiftUI capability probe — BLOCKING, FIRST  (D1–D7, G1)

SwiftUI's UI families (navigation/tab bars, toolbars, buttons & controls, search,
presentations, lists/scroll, and Liquid Glass) change every iOS release and model
knowledge goes stale; without verifying against live docs the file would encode
outdated component patterns. So before anything else, run the probe described in
`references/swiftui-capability-probe.md`: check the 14-day cache, query Apple's
docs via the xcode MCP against the pinned pages per family, **confirm, extend, AND
discover** (read the latest OS from the docs and pick up anything new — e.g.
post-WWDC betas), then stamp a single `swiftui` snapshot (`verifiedVia`,
`verifiedOn`, `cacheTtlDays`, `latestKnownOS`, per-family `capabilities` each with
a `since:` OS, `discovered[]`, `reduceTransparencyFallback: required`).

The baseline list in the reference is a floor, not a ceiling — treat anything
newer the docs reveal as discoverable, don't assume the list is complete.

If the xcode MCP is unavailable, do NOT silently fall back to memory. Ask the
user to choose: (a) wait / enable the MCP, (b) verify via the web
(WebFetch/WebSearch on developer.apple.com), or (c) proceed on model knowledge —
which stamps `verifiedVia: model-knowledge(!)` and a staleness note. See the
reference for the exact wording.

### 2. Resolve platform & deployment target  (G2)

Establish `platform` (ios) and `minTarget`. **Default to iOS 26+ unless the user
specifies otherwise** — this is the project baseline, so the full current Liquid
Glass surface is available out of the box and no reconcile is needed. Only when
the user explicitly names an older target (e.g. "must support iOS 17") does the
reconcile in step 3 do real work. Don't pester the user to confirm the target
when they didn't raise it — assume iOS 26 and state the assumption in the output.

When the brief is a `UX.md` (from `concept-to-ux-spec`), also read its **System
Integration** bullets: they state required capabilities tech-free ("system
permission to observe usage of user-selected apps", "system-level shortcut").
Map each to the iOS framework that provides it, check the framework's minimum OS
against `minTarget`, and note the capability → framework mapping in the Overview
prose so engineering inherits it.

### 3. Reconcile capabilities with the target  (D4)

For every probed capability (across all families, not just glass), compare its
`since:` OS to `minTarget`: never specify a component API newer than the
deployment target as if unconditionally available. Anything newer must be gated
behind `if #available(...)` with an opaque/tiered fallback, or dropped — and the
prose must say so. With the default iOS 26 target this is usually a no-op; an
older target (e.g. iOS 17) is where it does real work. This is the most common
footgun.

### 4. Take an aesthetic stance — BEFORE tokens  (F1, F3, F4)

A token file with no point of view drifts into safe defaults — gray neutrals, SF
Pro default, the system blue. Before emitting tokens, take a light but deliberate
stance, derived from the brand/brief, in a few lines:

- **Personality** — three adjectives + one material anchor ("matte aluminum", "a
  Moleskine", "warm paper") to check later choices against.
- **One signature** — a single memorable move; everything else stays calm and
  systemic so it can breathe.
- **Type voice** — a `fontDesign` personality + the weight contrast that carries
  hierarchy.
- **Dark as its own mood** — not a mechanical inversion of light.

Write it into the **Overview** prose; the rest of the file should trace back to
it. This is expression *within* the native and accessibility guardrails (F3, §E),
never at their expense. See `references/ios-aesthetic-levers.md` for the native
moves to spend on. Don't reflexively inherit the system blue or all-gray neutrals
when the brand asks for more character (F1).

### 5. Gather style input & emit tokens  (B1–B6, C4, D2, E2–E3)

Understand the brand/brief (a sentence, a screenshot, a brand doc — whatever the
user gives). If the user has a `UX.md` from the `concept-to-ux-spec` skill, its
**Surface** plane (Visual Tone, System Integration, Copy Voice, Motion & Feedback)
and the concept's Emotional Design Direction are a strong brief. A UX.md is
deliberately **platform-agnostic and qualitative** — its only platform assumption
is "mobile": intent in tech-free terms ("dark by default", "a soft tap at gesture
start"), motion as instant/fast/standard/slow tiers, system needs as abstract
capabilities. This DESIGN.md is where the platform enters. Your job:

- turn qualitative color/type intent into the normative token values the UX.md
  deliberately omits;
- map its motion tiers to concrete duration/easing tokens, and its feedback
  moments ("soft tap", "firm pulse") to concrete haptic types;
- reuse the UX.md's Capitalized Component Names verbatim in the `components`
  block, so the concept → UX → DESIGN → code chain stays greppable;
- honor explicit UX.md pins (e.g. "dark appearance required, no light theme at
  MVP") or call out the deviation with rationale;
- record provenance in the Overview prose — `Brief: UX.md (sha256-12: <hash>)`,
  computed with `shasum -a 256 UX.md | cut -c1-12` — so staleness is detectable.

Carry the step-4 stance into concrete values. Then emit the YAML
front matter following the iOS mapping:

- **colors** — semantic roles (label/background tiers, separator, accent…), each
  with a `*-dark` companion (→ one Asset Catalog colorset). Not arbitrary
  brand-hex-only names. (B1, B2)
- **typography** — every level carries a `textStyle` (Dynamic Type role) and, when
  non-default, a `fontDesign`. fontSize is the default at `.large`. (B3, B4)
- **spacing** — points, 8pt-based rhythm. **rounded** — dimensions only. (B5)
- **shapes** — `cornerStyle: continuous` (squircle) unless circular is justified.
  Corner style lives here, NEVER inside `rounded` (that is a lint error). (B6, A4)
- **components** — system-idiomatic, and grounded in the step-1 snapshot: pick the
  modern verified approach for each family (e.g. tab bar minimize-on-scroll,
  toolbar spacers, glassProminent primary action, search placement) rather than
  dated patterns. Interactive ones declare `minHitTarget: 44px`. iOS-specific
  props (material, cornerStyle, controlSize, feedback) are expected and lint only
  as warnings. (E4)
- **icons** — SF Symbols as a first-class block: roles with renderingMode/scale,
  weightSync. (C4)
- **motion / haptics / accessibility** — see the template; accessibility declares
  contrast targets, 44pt hit target, Dynamic Type to AX5, and reactions to the
  six system settings. (E2, E3)
- **swiftui** — the capability snapshot from step 1 (all families + `discovered[]`). (D2)

### 6. Emit prose sections  (C1–C3, B7, E5, F)

Write the prose: the 8 base sections in canonical order (Overview, Colors,
Typography, Layout, Elevation & Depth, Shapes, Components, Do's and Don'ts), then
the three iOS extensions (Motion & Feedback, Iconography, Accessibility), each
with its own Do's/Don'ts. Keep it terse and explain *why*. Tokens and prose must
stay coherent — no role described without a token, no token unexplained (B7). No
meaning may rest on color/motion/weight alone (E5).

### 7. Self-lint  (A1–A5)

Run `npx --yes @google/design.md lint <file>`. It must exit `0` with
`summary.errors == 0`. Fix any real error — most likely a non-dimension value in
`rounded` (move it to `shapes`, A4) or a broken token reference. Re-lint until
clean.

### 8. Report, filtering expected warnings  (A5, H)

A valid iOS file produces ~20–25 warnings by design — the format's "accept with
warning" behavior for iOS extensions. Filter these out of the user-facing report
using the allowlist in the checklist's §H (unrecognized iOS sub-tokens, "no
primary color", orphaned semantic/`*-dark` tokens, large-text contrast). Surface
only warnings that are NOT on the allowlist — those are real signals. Tell the
user the file is lint-clean and summarize what was generated.

## Notes

- Native-leaning by default: build on system semantics; make custom expression
  intentional and bounded (contract **F3**).
- If the user later wants Swift/`.xcassets` from this DESIGN.md, that is a
  separate skill — don't conflate (G4).
