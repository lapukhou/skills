---
name: designmd-to-swift
description: >-
  Generate native iOS code from an existing iOS DESIGN.md — an Asset Catalog
  (Colors.xcassets with light/dark color sets) plus SwiftUI extensions for
  colors, typography (Dynamic Type), and spacing/radius. This is the DOWNSTREAM
  build step AFTER a DESIGN.md exists: it turns the design tokens into compiling
  Swift + assets generated INSIDE an existing Xcode project (a DesignSystem folder
  in the app's synchronized group), so they build with no manual wiring and
  re-generate in place when the DESIGN.md changes. Use this skill WHENEVER
  the user wants to turn a DESIGN.md / design tokens into code or assets — e.g.
  "generate the Asset Catalog from our DESIGN.md", "export our design tokens to
  SwiftUI", "make Color and Font extensions from the design system", "turn
  design.md into .xcassets", "wire up our tokens as Swift". It expects a
  DESIGN.md in the `@google/design.md` iOS dialect (semantic colors with `*-dark`
  companions, typography with `textStyle`, `spacing`, `rounded`, `shapes`). Do
  NOT use it to CREATE or design the DESIGN.md itself (that is the `ios-design-md`
  skill), to write app screens/views, or for web/Android.
---

# DESIGN.md → Swift + Asset Catalog

Turn an iOS `DESIGN.md` into compiling native artifacts. This is the downstream
counterpart to `ios-design-md` (which authors the document). Output scope is
**core**: colors, typography, layout — not component styles, motion, or haptics.

The transform is deterministic and lives entirely in `scripts/generate.py`. This
skill's job is to run it against the right input, verify the output really
compiles, and hand the result over cleanly. See `references/output-spec.md` for
the exact output structure, naming rules, and rationale.

## Inputs

A `DESIGN.md` in the iOS dialect produced by `ios-design-md` — YAML front matter
with `colors` (semantic names; `X` paired with `X-dark`), `typography` (each
level carrying a `textStyle`), `spacing`, `rounded`, and `shapes.cornerStyle`.
If the user hasn't pointed at a file, ask which DESIGN.md to use.

Also required: an **existing Xcode 16+ iOS app project** (synchronized-folder
format) in the working tree. The DesignSystem is generated INSIDE it — never
beside the DESIGN.md. Step 1 resolves and validates it before anything runs.

## Procedure

### 1. Resolve the target Xcode project — BLOCKING, FIRST

The DesignSystem must land INSIDE the app project, not beside the DESIGN.md. The
generated `<output-dir>` for step 2 is computed here.

- Find the project: `find . -maxdepth 3 -name '*.xcodeproj' -not -path '*/.*'`.
  - **None found → STOP.** This skill does NOT scaffold a project. Ask the user to
    create an iOS App in Xcode (File ▸ New ▸ Project) or point at an existing
    `.xcodeproj`, then resume. Never write the DesignSystem outside a project.
  - **More than one → ask** which is the target app project.
- Confirm it is an Xcode 16+ **synchronized-folder** project: its
  `project.pbxproj` contains `PBXFileSystemSynchronizedRootGroup`
  (`grep -l PBXFileSystemSynchronizedRootGroup <proj>.xcodeproj/project.pbxproj`).
  If it does NOT, STOP and say only synchronized-folder projects are supported —
  there target membership is automatic; older formats would need manual
  `project.pbxproj` wiring, which is out of scope.
- Identify the app target's **synchronized source folder**: the directory (usually
  a sibling of the `.xcodeproj`, named after the app) that holds the app's Swift
  sources (`…App.swift`). Anything inside it is automatically part of the target.

The output path is `<app-source-folder>/DesignSystem`. Because it sits inside a
synchronized folder, every generated file — the `.xcassets` and the three
`.swift` files — joins the build target automatically, with **zero
`project.pbxproj` edits**.

### 2. Run the generator (into the project)

```bash
python3 scripts/generate.py <path/to/DESIGN.md> <app-source-folder>/DesignSystem
```

It prints a JSON report (counts of colorsets / typography / spacing / radius) and
writes into `<app-source-folder>/DesignSystem/` (clearing its prior generated
artifacts first, so tokens removed from DESIGN.md disappear on re-run):

- `Colors.xcassets/` — one `.colorset` per semantic color, each with a universal
  (light) entry and, when an `X-dark` companion exists, a dark appearance.
- `DesignSystem+Color.swift` — `Color` extension with semantic accessors
  (`Color.label`, `Color.accent`, …) backed by the asset names.
- `DesignSystem+Font.swift` — `enum AppFont` with Dynamic Type fonts
  (`AppFont.body`, …), namespaced so they never collide with SwiftUI's built-ins.
- `DesignSystem+Layout.swift` — `Spacing` / `Radius` constants (points) and a
  `dsCorner(_:)` continuous-corner `View` helper.

Requires PyYAML (`python3 -c "import yaml"`). If absent, install it
(`pip3 install pyyaml`) or tell the user — the parser needs it.

### 3. Verify it compiles (the oracle)

Don't trust generation blindly — this skill's whole value is *compiling* output.

- **Asset Catalog**: every `Contents.json` must be valid JSON (the script writes
  valid JSON; a quick `python3 -c "import json,glob; [json.load(open(f)) for f in
  glob.glob('<out>/**/Contents.json', recursive=True)]"` confirms).
- **Swift**: type-check against SwiftUI — `xcrun swiftc -typecheck <out>/*.swift`.
  Use `-typecheck`, NOT `-parse`: parse misses real errors like redeclaring a
  SwiftUI built-in. If no toolchain is available, say so and skip rather than
  claim it compiles.
- If type-check fails, read the error and fix the generator
  (`scripts/generate.py`) — don't hand-patch the generated files, or the next run
  regresses.

### 4. Round-trip check & report

Confirm every semantic color and typography token in the DESIGN.md is reflected
in the output (the report counts vs the front matter). Then tell the user what
was generated and how to adopt it:

- The DesignSystem folder is **already inside the project's synchronized group** —
  no drag-and-drop, no target-membership step. Just build; Xcode picks it up.
- Usage: `.foregroundStyle(.label)`, `.font(AppFont.body)`,
  `.padding(Spacing.md)`, `.dsCorner(Radius.lg)`.
- **Propagation:** whenever DESIGN.md changes, re-run step 2 with the **same**
  DesignSystem path. The generator clears and rewrites in place, so the edit flows
  into the project and the next build reflects it (added tokens appear, removed
  ones disappear).

## Notes & limits

- **Dynamic Type-first**: fonts map to `Font.system(<textStyle>, …)` so they
  scale; the px sizes in the DESIGN.md are design defaults, not hard pixels.
- **Out of scope (by design)**: component styles (ButtonStyle/view modifiers from
  the `components` block), motion, haptics, and SF Symbol wiring. Keep this skill
  single-purpose; those can be a later, separate generator.
- Idempotent: re-running clears its four generated artifacts (the `.xcassets` +
  three `.swift` files) and rewrites them — safe to run on every DESIGN.md change;
  it never touches other files in the DesignSystem folder.
