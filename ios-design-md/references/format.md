# Stillwater — an iOS-profile DESIGN.md

A worked example of what a `DESIGN.md` could look like for an **iOS app** (iPhone,
iOS 26 / Liquid Glass era). It keeps the base format — YAML token front matter +
markdown rationale, canonical section order — but extends it with an **iOS profile**
where the web-CSS model doesn't fit Apple platforms.

Every iOS decision below is grounded in Apple's live Human Interface Guidelines (HIG).

## What changes vs. the base (web) spec

| Concern | Base spec (web) | iOS profile | HIG basis |
|---|---|---|---|
| Units | `px` / `rem` / `em`, sRGB | `pt`; Display P3 wide gamut | — |
| `platform` | implicit web | `platform: ios`, `minimumOS` | — |
| Color value | one hex per token | `light`/`dark` (+ `lightHC`/`darkHC`) pair, **or** `system: <name>` | [Dark Mode › iOS](https://developer.apple.com/design/human-interface-guidelines/dark-mode#iOS-iPadOS), [Color › System colors](https://developer.apple.com/design/human-interface-guidelines/color#System-colors) |
| Typography | `fontFamily` + `fontSize:16px` | `textStyle` (Dynamic Type) + `weight`/`design`; size is non-normative | [Typography › Specifications](https://developer.apple.com/design/human-interface-guidelines/typography#Specifications), [Supporting Dynamic Type](https://developer.apple.com/design/human-interface-guidelines/typography#Supporting-Dynamic-Type) |
| Depth | `box-shadow`, `backdrop-filter: blur()` | `materials:` — Liquid Glass (functional layer) + standard materials (content layer) | [Materials](https://developer.apple.com/design/human-interface-guidelines/materials#Liquid-Glass) |
| Corners | `rounded: 8px` | `radius: { value, style: continuous \| capsule }` + concentricity | [Path.addRoundedRect (`.continuous` default)](https://developer.apple.com/documentation/swiftui/path/addroundedrect(in:cornerradii:style:transform:)) |
| Icons | image assets | `symbols:` — SF Symbols mode/weight/scale | [SF Symbols › Rendering modes](https://developer.apple.com/design/human-interface-guidelines/sf-symbols#Rendering-modes) |
| Component states | `:hover`, `:active` | `highlighted` / `disabled` / `selected` (no hover on touch) | [Buttons › Style](https://developer.apple.com/design/human-interface-guidelines/buttons#Style) |
| Component styling | raw CSS props | `style:` = SwiftUI `buttonStyle` (`bordered`, `borderedProminent`, `glass`, `glassProminent`), `controlSize`, `tint` | [PrimitiveButtonStyle](https://developer.apple.com/documentation/swiftui/primitivebuttonstyle#Getting-built-in-button-styles) |
| New sections | — | `motion:` (springs), `haptics:` (`UIFeedbackGenerator`) | [Motion](https://developer.apple.com/design/human-interface-guidelines/motion), [Feedback](https://developer.apple.com/design/human-interface-guidelines/feedback) |
| Lint focus | WCAG contrast | + contrast on **both** appearances, ≥ 44pt hit target, reduce-transparency fallback, Dynamic-Type escape hatch | [Color › Best practices](https://developer.apple.com/design/human-interface-guidelines/color#Best-practices) |
| Export targets | Tailwind / CSS / DTCG | Asset Catalog Color Sets (light/dark), generated SwiftUI `Color`/`Font` extensions | [Asset management › Colors](https://developer.apple.com/documentation/xcode/asset-management#Colors) |

## Reference: Dynamic Type default sizes (Large / default)

The `textStyle` tokens resolve to these system defaults; they scale per the user's
setting (xSmall…AX5), so they're documentation, not normative values.
Source: [HIG › Typography › Specifications](https://developer.apple.com/design/human-interface-guidelines/typography#Specifications).

| Style | Weight | Size (pt) | Leading (pt) | Emphasized |
|---|---|---|---|---|
| Large Title | Regular | 34 | 41 | Bold |
| Title 1 | Regular | 28 | 34 | Bold |
| Title 2 | Regular | 22 | 28 | Bold |
| Title 3 | Regular | 20 | 25 | Semibold |
| Headline | Semibold | 17 | 22 | Semibold |
| Body | Regular | 17 | 22 | Semibold |
| Callout | Regular | 16 | 21 | Semibold |
| Subhead | Regular | 15 | 20 | Semibold |
| Footnote | Regular | 13 | 18 | Semibold |
| Caption 1 | Regular | 12 | 16 | Semibold |
| Caption 2 | Regular | 11 | 13 | Semibold |

## Two ways to ship this

- **A — cross-platform core + iOS profile** (shown here): one format, `platform: ios`
  unlocks `materials`/`symbols`/`haptics` and color light/dark pairs. Lets a brand keep
  its web and iOS systems side by side and diff them.
- **B — a dedicated `DESIGN.ios.md` dialect:** a clean iOS-only schema with no web
  legacy. Simpler per-file, but duplicates tooling.

This example follows **A**.

## Open questions for the format

- Should `system:` color references be a fixed enum the linter validates, or open?
- How to express `Increase Contrast` — per-color `*HC` keys (as here) or a separate map?
- Where do app-icon, launch screen, and Live Activity / widget tokens live?
- Do `motion` springs belong in tokens at all, or only in prose?
