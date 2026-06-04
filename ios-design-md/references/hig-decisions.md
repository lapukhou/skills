# HIG-grounded defaults

The reasoning and Apple HIG citations behind the iOS-profile token choices. This is a
*summary for fast authoring* — for any live design judgment (the right component, whether
a contrast passes, a current iOS-26 behavior), invoke the **apple-hig-expert** skill, which
queries Apple's docs directly. Don't treat the numbers here as a substitute for that.

## Colors

- **Prefer system semantic colors for structure.** `label`/`secondaryLabel`/`tertiaryLabel`,
  `separator`, and the system/grouped background tiers adapt to light, dark, and Increased
  Contrast automatically. Don't hard-code their values and don't repurpose them (e.g. never
  use `separator` as a text color). — [Color › System colors](https://developer.apple.com/design/human-interface-guidelines/color#System-colors), [Color › iOS, iPadOS](https://developer.apple.com/design/human-interface-guidelines/color#iOS-iPadOS)
- **Use the grouped background set** when the screen is List/Form-driven; the plain system
  set otherwise. Primary = overall view, secondary = grouped content, tertiary = nested.
- **Custom colors define both light and dark** (and ideally `lightHC`/`darkHC`). Apple:
  *"Even if your app ships in a single appearance mode, provide both light and dark colors
  to support Liquid Glass adaptivity."* Aim ≥ 4.5:1 contrast; ≥ 7:1 for small custom text.
  — [Dark Mode](https://developer.apple.com/design/human-interface-guidelines/dark-mode#iOS-iPadOS), [Color › Best practices](https://developer.apple.com/design/human-interface-guidelines/color#Best-practices)
- **Accent sparingly.** On Liquid Glass, color the *background* of one prominent control
  (the primary action), not every label/toolbar button. — [Color › Liquid Glass color](https://developer.apple.com/design/human-interface-guidelines/color#Liquid-Glass-color)

## Typography (Dynamic Type)

Build tokens from text styles so text scales with the user's setting; never ship fixed sizes.
Default sizes at the **Large** content size (documentation, not normative — they scale):
— [Typography › Specifications](https://developer.apple.com/design/human-interface-guidelines/typography#Specifications)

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

- System font is SF Pro; `design: rounded` (SF Pro Rounded) / `serif` (New York) sets voice.
- Custom fonts must still scale via `UIFontMetrics` relative to a text style.
- Layout must stay legible from xSmall up to the AX5 accessibility sizes. — [Supporting Dynamic Type](https://developer.apple.com/design/human-interface-guidelines/typography#Supporting-Dynamic-Type)

## Materials & Liquid Glass (iOS 26)

- **Liquid Glass = functional layer** (bars, sheets, controls, navigation). It floats above
  content; system components adopt it automatically — don't add custom backgrounds that
  fight it. Variants: `regular` (default, keeps legibility) and `clear` (for rich media).
- **Standard materials** (`ultraThin`…`thick`) create depth **within the content layer**.
- **Don't put glass in the content layer.** — [Materials › Liquid Glass](https://developer.apple.com/design/human-interface-guidelines/materials#Liquid-Glass), [Materials › iOS, iPadOS](https://developer.apple.com/design/human-interface-guidelines/materials#iOS-iPadOS)
- **Clear glass over bright media** needs a ~35% dim layer for legibility.
- **Reduce Transparency / Increase Contrast** adapt system components automatically; test
  any custom glass under both, and provide an opaque fallback.

## Shapes

- Corners are **continuous** (squircle), not circular — `RoundedRectangle(…, style: .continuous)`.
  Pills use `Capsule`. When nesting, inner radius = outer radius − padding (concentricity).

## Buttons & controls (iOS 26)

- SwiftUI styles: `bordered`, `borderedProminent`, `glass`, `glassProminent`, `plain`.
  Use a prominent style for the **one** most-likely action; keep prominent buttons to one or
  two per view. — [Buttons › Style](https://developer.apple.com/design/human-interface-guidelines/buttons#Style)
- No hover on touch: design `highlighted` / `selected` / `disabled`.

## SF Symbols

- Four rendering modes — `monochrome`, `hierarchical` (one tint, depth via opacity),
  `palette` (your colors per layer), `multicolor` (intrinsic, use when color carries meaning).
- Match symbol **weight** to adjacent text weight; size by **scale** (relative to cap height)
  so icons track Dynamic Type. — [SF Symbols › Rendering modes](https://developer.apple.com/design/human-interface-guidelines/sf-symbols#Rendering-modes), [Weights and scales](https://developer.apple.com/design/human-interface-guidelines/sf-symbols#Weights-and-scales)

## Layout & motion

- **44×44pt** minimum tap target. — [Layout](https://developer.apple.com/design/human-interface-guidelines/layout)
- Respect safe areas, layout margins (~20pt), and the readable content width for long text.
- Prefer spring animations (the system default). Honor **Reduce Motion**: swap movement for a
  cross-fade and drop decorative pulses. — [Motion](https://developer.apple.com/design/human-interface-guidelines/motion)
