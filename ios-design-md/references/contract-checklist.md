# iOS DESIGN.md — Contract Checklist

The single source of truth for the iOS DESIGN.md skill. It plays three roles:

1. **Self-validation** — the skill runs every item against its own output before returning.
2. **Eval rubric** — the benchmark checker scores generated files against these items.
3. **Authoring contract** — every step in SKILL.md must satisfy the items it touches.

**Verification legend**
- `M` (mechanical) — checkable by `lint` and/or grep; the eval harness automates it.
- `J` (judge) — requires an LLM judge (taste, coherence) — no mechanical oracle.

**Severity legend**
- `MUST` — failure = the output is rejected (skill re-runs / eval scores 0 for that item).
- `SHOULD` — failure = warning; allowed but counted against quality.

Reference output that satisfies this checklist: `DESIGN.ios.template.md`.

---

## A. Format & lint conformance

| ID | Severity | V | Requirement | Check |
|----|----------|---|-------------|-------|
| A1 | MUST | M | Lint passes with zero errors. | `npx @google/design.md lint <file>` exits `0`; `summary.errors == 0`. |
| A2 | MUST | M | Valid YAML front matter delimited by `---` fences; parses. | Lint does not emit a parse/structure error. |
| A3 | MUST | M | Canonical sections appear in spec order; no duplicate `##` headings. | No `section-order` *error*; no duplicate-heading error. (Order warning tolerated only if justified.) |
| A4 | MUST | M | `rounded` contains ONLY dimensions — corner *style* lives in `shapes:`, never in `rounded`. | grep: `rounded:` block has no non-dimension string values; `shapes.cornerStyle` exists. (This was the one real lint error we hit.) |
| A5 | SHOULD | M | Only the known iOS extension warnings remain; no unexpected warning classes. | All warnings match the allowlist in §H; count is explainable. |

## B. Token semantics (iOS mapping)

| ID | Severity | V | Requirement | Check |
|----|----------|---|-------------|-------|
| B1 | MUST | M | Colors are semantic-role names (label/background tiers, separator, accent…), not arbitrary brand-hex-only names. | grep for semantic keys: at least `label`, a `*-background`, `accent`. |
| B2 | MUST | M | Dark mode is represented (either `*-dark` companions or documented semantic-only strategy). | grep `-dark` companions OR an explicit colors-prose note on Dark strategy. |
| B3 | MUST | M | Typography levels map to system text styles via `textStyle:`. | Every `typography.*` entry has a `textStyle` field with a valid `Font.TextStyle` value. |
| B4 | SHOULD | M | `fontDesign` declared where non-default (rounded/serif/monospaced). | Present when prose mentions a non-SF-Pro/system-variant choice. |
| B5 | MUST | M | Spacing/rounded values are in points and follow an 8pt-based rhythm. | `spacing` has an 8-multiple base; no px-as-web-pixels semantics in prose. |
| B6 | MUST | M | Continuous corners declared (`shapes.cornerStyle: continuous`) unless prose justifies circular. | `shapes.cornerStyle` present. |
| B7 | SHOULD | J | Token values and prose rationale are consistent (no color/role described in prose that lacks a token, and vice versa). | Judge: prose ↔ tokens coherence. |

## C. Required sections & structure

| ID | Severity | V | Requirement | Check |
|----|----------|---|-------------|-------|
| C1 | MUST | M | Base sections present: Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Components, Do's and Don'ts. | grep `##` headings (aliases allowed per spec). |
| C2 | MUST | M | Extended iOS sections present: Motion & Feedback, Iconography, Accessibility. | grep the three `##` headings. |
| C3 | SHOULD | M | Each extended section carries its own Do's/Don'ts subsection. | grep `Do's and Don'ts` / `Do:` / `Don't:` within each. |
| C4 | MUST | M | SF Symbols treated as first-class: `icons:` block with role/renderingMode/scale. | `icons.roles` exists with renderingMode + scale fields. |

## D. SwiftUI capability freshness (the headline requirement)

| ID | Severity | V | Requirement | Check |
|----|----------|---|-------------|-------|
| D1 | MUST | M | A SwiftUI capability probe ran (or was explicitly waived by the user). | `swiftui` snapshot block exists. |
| D2 | MUST | M | Snapshot stamped: `verifiedVia`, `verifiedOn`, `cacheTtlDays`, `latestKnownOS`, per-family `capabilities` (each item with `since:`), `discovered[]`, `reduceTransparencyFallback`. | All fields present; `capabilities` covers the core families. |
| D3 | MUST | M | `verifiedVia` honestly reflects the source; model-knowledge is loudly marked. | Value ∈ {`xcode-mcp`, `web`, `model-knowledge(!)`}. |
| D4 | MUST | M | Every capability used (ALL families, not just glass) is reconciled with `minTarget` — nothing newer than the target is specified as unconditionally available. | For each used capability, `since:` ≤ `minTarget`, else prose shows `#available` gating + opaque fallback. |
| D5 | MUST | M | Every glass/material surface has an opaque Reduce-Transparency fallback. | `swiftui.reduceTransparencyFallback: required` AND Accessibility section states it. |
| D6 | SHOULD | J | Snapshot reflects the *current* surface — probe confirmed/extended the baseline AND ran discovery (read `latestKnownOS` from docs; new/post-WWDC APIs land in `discovered[]`, not echoed-baseline-only). | Judge vs probe output: latestKnownOS read not assumed; new/removed APIs reflected. |
| D7 | SHOULD | M | Snapshot freshness: a reused snapshot is `verifiedVia` xcode-mcp/web AND `verifiedOn` within `cacheTtlDays` (default 14); re-probed otherwise and at release boundaries. | `verifiedOn` within TTL or evidence of a fresh probe. |

## E. Accessibility gates

| ID | Severity | V | Requirement | Check |
|----|----------|---|-------------|-------|
| E1 | MUST | M | Component bg/text pairs meet WCAG AA, OR a documented large-text exemption (≥3:1 for ≥17pt bold). | No `contrast-ratio` finding unaccounted for; exemptions noted in prose. |
| E2 | MUST | M | `accessibility` block declares contrast targets, `hitTarget.min: 44px`, Dynamic Type up to AX5. | Fields present. |
| E3 | MUST | M | Required reactions to system settings declared (ReduceMotion, ReduceTransparency, BoldText, DifferentiateWithoutColor, IncreaseContrast, ShowButtonShapes). | `respectsSystemSettings` covers all six. |
| E4 | SHOULD | M | Interactive components declare `minHitTarget` ≥ 44px. | grep component `minHitTarget`. |
| E5 | MUST | J | No meaning conveyed by color/motion/weight alone (each has a second channel). | Judge: state encodings have shape/text/glyph backup. |

## F. Coherence & output quality (judge-only)

| ID | Severity | V | Requirement | Check |
|----|----------|---|-------------|-------|
| F1 | MUST | J | Output reflects the *input brand/style* — not a verbatim copy of the reference template. | Judge: distinct palette/typography/voice appropriate to the brief. |
| F2 | SHOULD | J | Prose is terse, specific, and actionable (rationale explains *why*, not filler). | Judge: signal-to-noise. |
| F3 | SHOULD | J | Native-leaning: builds on system semantics; custom expression is intentional and bounded. | Judge: idiomatic iOS, not web-port aesthetics. |
| F4 | SHOULD | J | A deliberate aesthetic stance is present and coheres: a personality + material anchor, one signature move, a type voice — and it survives Dark Mode, Dynamic Type, and Reduce Transparency. Not the reference's default look (gray neutrals, system blue, SF Pro default). | Judge: distinct, intentional POV (per the step-4 stance) that holds under accessibility settings. |

## G. Process & provenance (skill-run invariants)

| ID | Severity | V | Requirement | Check |
|----|----------|---|-------------|-------|
| G1 | MUST | — | SwiftUI capability probe is the FIRST step and is blocking; on MCP-unavailable the skill ASKS (wait / web / model-knowledge(!)) — never silent fallback. | Trace/log of the run shows the probe ran before token emission. |
| G2 | MUST | — | `platform` and `minTarget` are resolved before glass reconcile. **Default `minTarget` is iOS 26** unless the user specifies otherwise (don't pester to confirm); an older target is an explicit override that activates D4. | Front matter has `platform` + `minTarget`; if unstated by user, equals `iOS 26` and the output states the assumption. |
| G3 | MUST | — | Skill self-lints before returning and reports a warning summary filtered by §H. | Run output includes a lint summary. |
| G4 | SHOULD | — | Skill produces ONLY the DESIGN.md — no Swift/.xcassets (that is a separate downstream skill). | Single artifact emitted. |

## H. Expected-warning allowlist (for §A5 filtering)

These lint warnings are EXPECTED for valid iOS files (the format's "accept with warning" behavior) and must be filtered out of the user-facing report:

- **"not recognized component sub-token"** for any legitimate iOS styling concept. The format only knows `backgroundColor/textColor/typography/rounded/padding/size/height/width`; every other real iOS property is expected here. Commonly seen: `cornerStyle`, `material`, `minHitTarget`, `controlSize`, `feedback`, `symbol`, `symbolRenderingMode`, `tintColor`, `trackColor`, `placement`, `behavior`. The list is open-ended — judge by "is this a plausible iOS styling property?", not by membership in a fixed enum.
- `No 'primary' color defined` — iOS uses `accent`/`label` semantics intentionally.
- `orphaned-tokens` for semantic/`*-dark` companions not wired to a component (expected for a semantic palette).
- `contrast-ratio` warnings on pairs that qualify as large text (≥17pt bold / ≥20pt regular → 3:1 threshold) — verify, then suppress.

A warning that is NOT one of the above classes is a real signal and must surface. In particular: broken token refs, section-order errors, contrast failures on normal-size text, and any non-dimension value in `rounded`/`spacing`.

---

## How the three roles consume this

- **Self-validation (in SKILL.md, step 7–8):** run A1–A5, then assert all `MUST/M` items by lint+grep; surface failures and regenerate the offending section.
- **Eval rubric (Phase 2 checker):** mechanical pass over all `M` items → pass/fail; judge pass over `J` items → 0–2 score; report per-item + aggregate + variance across runs.
- **Authoring contract (Phase 1):** each SKILL.md step cites the item IDs it guarantees (e.g. probe step → D1–D6, G1; token step → B1–B6).
