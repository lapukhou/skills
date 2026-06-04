---
name: ios-design-md
description: >-
  Create, validate, and export a DESIGN.md visual-identity / design-system file for an
  iOS (iPhone) app — the token + prose source of truth a coding agent reads before
  building any SwiftUI UI. Use this whenever the user wants to define or update how an
  iOS app looks (colors, typography, materials, corner shapes, SF Symbols, motion,
  haptics), asks for a "design system", "visual identity", "design tokens", "DESIGN.md",
  or "style guide" for an iPhone / iOS / SwiftUI app, or wants to generate a SwiftUI
  DesignSystem.swift plus an Asset Catalog (Color Sets) from such tokens. Also use to
  author an iOS DESIGN.md from an app concept or a described "vibe", or to validate an
  existing one. Authoring or updating a file always includes a mandatory HIG validation
  pass (grounded via the apple-hig-expert skill) before export. Do NOT use for the base
  web DESIGN.md format (CSS/Tailwind, px/rem),
  for pure Human Interface Guidelines review of an existing screen (use
  apple-hig-expert), or for pure SwiftUI implementation/debugging with no design-token
  work (use swiftui-expert-skill).
---

# iOS DESIGN.md

## What this is

A `DESIGN.md` is a self-contained, plain-text description of a product's visual identity
for coding agents: **YAML front matter** (machine-readable design tokens) + **markdown
prose** (the rationale and guardrails). The tokens are normative; the prose explains how
to apply them. Its everyday value is being a **persistent style memory** — the file an
agent reads before any UI task, so generated screens stay consistent without re-describing
the look each time.

This skill handles the **iOS profile** (`platform: ios`) — the dialect adapted to Apple
platforms, which differs from the base web format in concrete ways: points instead of
px/rem, light/dark color pairs and system semantic colors, Dynamic Type instead of fixed
font sizes, materials / Liquid Glass instead of box-shadows, continuous (squircle) corners,
SF Symbols, motion springs, and haptics. The full delta table and the format reference live
in `references/format.md` — read it before authoring.

## The lifecycle

A DESIGN.md has four verbs. Detect which one the user needs and jump in.

1. **Author** — create or substantially extend a DESIGN.md from a concept + a vibe.
2. **Validate** — a required two-part gate: **structural** (the bundled checker) **and HIG**
   (a design-soundness review grounded via the apple-hig-expert skill). Both run on every
   authored or updated file before it's considered done.
3. **Export** — turn the file into `DesignSystem.swift` + `Assets.xcassets`.
4. **Integrate** — wire those exported files into an existing Xcode project so the app
   actually obeys the tokens. This is the "last mile" that connects the .md to running code.

Most "make me a design system for my app" requests are **Author → Validate → Export →
Integrate** in sequence. A "generate the Swift/assets" request is **Export** (+ Integrate if
there's a real project). A "wire this into my app" request is just **Integrate**. If you
author or change tokens along the way, the Validate gate (including HIG) applies before you
export or integrate.

Why HIG validation is mandatory, not optional: a DESIGN.md is read by the agent before
*every* UI task, so a guideline flaw baked into the tokens or prose (a contrast that fails
in dark mode, glass in the content layer, a sub-44pt control) silently propagates into every
screen generated from it. The cheapest place to catch a HIG problem is once, at the source —
not N times across N screens. So the HIG pass is a gate, not a nicety.

---

## Author

The goal is a file that is (a) valid, (b) idiomatic for iOS, and (c) actually reflects the
product's personality — not a generic token dump.

**Step 1 — Gather the inputs.** You need two things; ask only for what's missing:
- **The product**: what the app is and its personality (1–2 sentences). If a `concept.md` /
  `prd.md` exists, read it.
- **The vibe**: 1–3 reference points or adjectives ("calm, like a paper notebook";
  "neon arcade"; "a specific app they admire"). This drives accent color, font `design`
  (rounded/serif/default), corner softness, and density.

**Step 2 — Start from the template.** Copy `assets/template.DESIGN.md` and fill it in.
`assets/example-stillwater.DESIGN.md` is a complete worked example to pattern-match against.

**Step 3 — Fill the tokens, following these iOS defaults** (the *why* is in
`references/hig-decisions.md`, with HIG citations — read it for any non-obvious call):
- **Colors**: prefer **system semantic colors** (`{ system: label }`, `separator`,
  grouped/system backgrounds) for anything structural — they adapt to light/dark and
  contrast for free. Reserve **custom colors** (the accent + a few brand colors) for
  identity, and use the accent *sparingly*. Every custom color defines **both `light`
  and `dark`** (plus `lightHC`/`darkHC` when contrast matters), even for a light-only app.
- **Typography**: build each token from a **Dynamic Type `textStyle`** (largeTitle…caption2)
  + optional `weight`/`design`/`features`. Never hard-code point sizes — text must scale
  with the user's setting. Use `design: rounded`/`serif` to set voice; `monospacedDigit`
  for tickers/timers.
- **Shapes**: corners are **continuous** (squircle), not circular; use `capsule` for pills.
- **Materials**: Liquid Glass (`glass-regular`/`glass-clear`) belongs to the **functional
  layer** (bars, sheets, floating controls) and is mostly system-provided; standard
  materials (`thin`…`thick`) go in the **content layer**. Don't put glass in content.
- **Components**: style via system primitives (`buttonStyle`, `controlSize`, `tint`), not
  raw CSS. There is no hover on touch — design `highlighted`/`selected`/`disabled`. Keep
  tap targets ≥ **44pt**.

**Step 4 — Write the prose**, in the canonical section order (Overview, Colors, Typography,
Layout, Materials & Depth, Shapes, Components, Do's and Don'ts). Keep it short and specific
to *this* product. The **Do's and Don'ts** section is where the guardrails live — this is
deliberately the home for the rules that a separate linter would otherwise check (accent
sparingly, system colors for structure, Dynamic Type, glass only in the functional layer,
≥44pt, test Reduce Motion/Transparency). The template ships a strong default set; tailor it.

**Step 5 — Ground decisions in HIG as you go.** This skill does **not** re-encode Apple's
Human Interface Guidelines. When a design call is non-obvious (is this the right component?
does this contrast pass? is this on-platform?), invoke the **apple-hig-expert** skill, which
grounds answers in live Apple docs. Don't guess HIG specifics from memory. This inline
grounding does not replace the mandatory HIG review at the Validate gate — it just reduces
what that review finds.

**Step 6 — Run the Validate gate before declaring done** (see below). This is **both** the
structural check (authoring silently-broken YAML is the most common failure) **and** the
mandatory HIG review. Don't present a DESIGN.md as finished, and don't export it, until both
have run and any HIG blockers are resolved or explicitly accepted by the user.

---

## Validate

Validation is a **two-part gate**. Run both before declaring a file done or exporting it.
Part 1 is mechanical and fast; Part 2 is the mandatory HIG review. The full HIG procedure —
the dimension checklist, how to invoke the expert, how to triage findings — is in
`references/hig-review.md`. **Read it and follow it; don't improvise the HIG pass.**

### Part 1 — Structural (mechanical)

Run the bundled checker, then the exporter as a dry run:

```bash
python3 scripts/validate.py path/to/DESIGN.md
```

It catches two classes of problem:
- **Silent YAML drops** — e.g. a key written `bg-raised:{ system: … }` with no space after
  the colon. YAML quietly discards it, the token vanishes, and nothing errors. The checker
  flags any `key:`-without-space and compares raw vs parsed token counts.
- **Structural / profile errors** — missing `light`/`dark` on a custom color, an unknown
  `textStyle`, a `radius` with `style: capsule` that also sets a `value`, etc. (It uses
  `jsonschema` against `assets/ios-profile.schema.json` if that library is installed, and
  falls back to built-in structural checks otherwise.)

Then confirm it actually exports (if it exports, the shape is sound):

```bash
python3 scripts/export-ios.py path/to/DESIGN.md --out /tmp/ds-check
```

### Part 2 — HIG review (mandatory, design-soundness)

The structural check proves the file is *well-formed*; it says nothing about whether the
design itself is *sound*. That judgment belongs to Apple's guidelines, and this skill does
not re-encode them — so route it to the **apple-hig-expert** skill, which reviews the design
spec against live Apple docs and returns cited findings.

Procedure (full version in `references/hig-review.md`):
1. Invoke **apple-hig-expert** with the DESIGN.md as the artifact, asking it to review the
   design-system decisions across the standard dimensions — color (contrast in both
   appearances, system-vs-custom, accent restraint), Dynamic Type, materials / Liquid Glass
   placement, corner shape, component styles & states, 44pt targets & layout margins, SF
   Symbols, and motion / Reduce Motion.
2. Triage the findings into **blockers** (a real HIG violation that would ship into every
   screen) and **advisories** (judgment calls / nice-to-haves).
3. **Resolve blockers** by editing the tokens or the Do's/Don'ts prose, then re-run Part 1.
4. Surface the cited findings to the user. Do **not** export with unresolved blockers unless
   the user explicitly accepts them.

This is the gate's whole point: fix a guideline problem once, in the source of truth, rather
than letting it propagate into N generated screens.

---

## Export

Turn the tokens into artifacts Xcode consumes directly:

```bash
python3 scripts/export-ios.py path/to/DESIGN.md --out <build-dir> [--accent-name AccentColor]
```

Produces:
- `<build-dir>/Assets.xcassets/` — a `.colorset` per **custom** color with appearance-qualified
  entries (light / dark / high-contrast), plus an `AccentColor` set from `tintColor`. System
  colors are intentionally skipped — the OS resolves them at runtime.
- `<build-dir>/DesignSystem.swift` — `enum DS` with `Colors`, `Typography` (as scaling
  `Font.system(.style, design:)`), `Spacing`, `Radius`, `Materials`, `Motion`, `Haptics`.

Why export at all rather than letting an agent inline values: (1) light/dark/contrast
adaptation must live in an Asset Catalog to be resolved by iOS at runtime — it can't be a
hard-coded hex; (2) one generated source of truth means "edit a token, regenerate, every
view updates" instead of hex drifting across the codebase.

`--out` (above) produces a standalone folder. To wire straight into an existing project,
use `--into` — see **Integrate** next.

---

## Integrate

Export drops files in a folder; Integrate puts them where the Xcode target actually picks
them up. There are real footguns here (clobbering the project's `AppIcon`, files not in the
target), so prefer the one-shot mode and read `references/integrate.md` before doing it by hand.

**One-shot (preferred).** Point the exporter at the project's existing asset catalog:

```bash
python3 scripts/export-ios.py path/to/DESIGN.md --into path/to/YourApp/Assets.xcassets
```

This merges each custom `*.colorset` into that catalog **without touching its `Contents.json`
or `AppIcon`**, overwrites `AccentColor` from `tintColor` (so the app's global accent becomes
the DESIGN.md accent — call this out to the user), and writes `DesignSystem.swift` to the
catalog's parent folder (the source dir). Override the Swift destination with `--swift-out`.

**Then:**
- **Target membership.** Xcode 16+ projects use synchronized file groups, so a file dropped
  in the source folder is auto-included — nothing to do. Older projects need
  `DesignSystem.swift` added to the target manually (it won't compile otherwise).
- **Consume the tokens.** UI code now references `DS.Colors.accent`, `DS.Typography.body`,
  `DS.Radius.lg`, `.buttonStyle(.glassProminent).tint(DS.Colors.accent)`, etc. This is where
  the .md finally drives the pixels.
- **Verify by building** (`xcodebuild … build`, or ask the user to build in Xcode). A clean
  build is the real proof the integration took.

The full procedure, manual fallback, and gotchas are in `references/integrate.md`.

---

## File map

- `references/format.md` — the iOS profile: delta-vs-web table, section order, Dynamic Type
  size reference. **Read before authoring.**
- `references/hig-decisions.md` — the HIG-grounded defaults + citations behind the tokens.
- `references/hig-review.md` — the mandatory HIG validation procedure: dimension checklist,
  how to drive apple-hig-expert, how to triage and record findings. **Read before the Validate gate.**
- `references/integrate.md` — wiring exported files into a real Xcode project: the `--into`
  one-shot, the manual fallback, target membership, AccentColor, and the gotchas. **Read before Integrate.**
- `assets/template.DESIGN.md` — empty skeleton to copy.
- `assets/example-stillwater.DESIGN.md` — complete worked example.
- `assets/ios-profile.schema.json` — front-matter schema (used by `validate.py`).
- `scripts/export-ios.py` — the exporter.
- `scripts/validate.py` — the checker.

## Out of scope

- **Making the agent always read DESIGN.md before UI work** is a *project convention*
  (a line in `CLAUDE.md` or a hook), not this skill's job. Mention it if the user asks how
  to operationalize the file, but don't try to enforce it from here.
- This skill runs a mandatory HIG review **of the design system** (via apple-hig-expert) as
  its Validate gate. Ad-hoc HIG review of an already-built **screen** is apple-hig-expert's
  own job — invoke it directly for that, no need to route through this skill. SwiftUI
  implementation → **swiftui-expert-skill**.
