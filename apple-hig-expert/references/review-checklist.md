# iOS Review Checklist

Use this in review mode. Don't apply every dimension to every artifact — pick the ones that fit. Order findings by user impact (accessibility > convention violation > polish). For each finding, cite the HIG section that governs it; if you haven't fetched it this session, run `DocumentationSearch` first.

## 1. Information architecture / navigation

- **Top-level structure clear?** Tab bar for top-level sections of the app; navigation stack for hierarchical drill-down; sheet for self-contained scoped tasks. Don't mix metaphors.
  - HIG > [Tab bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars) — *"Use a tab bar to support navigation, not to provide actions."*
- **Tab count reasonable?** ≤ 5 visible tabs on iPhone. If more, the OS collapses extras into an overflow "More" tab — which buries content. If you genuinely have more sections, consider a sidebar/adaptive tab bar pattern.
- **Tab bar persistence?** Tab bar should stay visible across sections so users know where they are. Exception: full-screen modal sheets that intentionally take over.
- **Don't hide/disable tab buttons** based on state. If a section has no content, explain why; don't gray out the tab — it makes the app feel unstable.
- **Back/close affordances are standard.** Use the system back chevron and system close (X) — don't relabel them "Back" / "Close" in text or replace with custom capsule buttons.
  - HIG > [Toolbars > Navigation](https://developer.apple.com/design/human-interface-guidelines/toolbars)

## 2. Layout

- **Respects safe area.** Content avoids the Dynamic Island, home indicator, and any system bars. Use `safeAreaInset` / `safeAreaPadding` rather than ignoring safe area unless the content is genuinely full-bleed (photo, map, video).
  - HIG > [Layout > Guides and safe areas](https://developer.apple.com/design/human-interface-guidelines/layout)
- **Standard margins.** iOS uses ~16 pt horizontal margins by default; deviate only with intent. Tighter margins (e.g., 11 pt) read as "compact grouping" — use them for grids, not body content.
- **Touch targets ≥ 44×44 pt.** Tap-sized controls below this fail usability and accessibility audits. Especially watch icon-only buttons.
- **Reading width.** Long lines of body text on full iPhone width can hurt readability; consider constraining or letting Dynamic Type adapt.

## 3. Typography & Dynamic Type

- **Uses semantic text styles** (`.body`, `.headline`, `.title2`, etc.) rather than hard-coded point sizes. Hard-coded sizes don't scale with the user's preferred text size.
  - HIG > [Typography > Supporting Dynamic Type](https://developer.apple.com/design/human-interface-guidelines/typography)
- **Tested at AX1–AX5.** The accessibility sizes (AX1–AX5) get most apps in trouble: text truncates, icons stay tiny, multi-column layouts crowd. Check that hierarchy still reads at AX5.
- **Icons scale with text.** Use SF Symbols inline so they grow with surrounding text. If you use bitmap icons next to text, they shouldn't visually shrink at AX sizes.
- **Avoid sub-11-pt fonts.** Anything smaller than 11 pt is hard for many people to read.
- **Title-case headers, not all-caps.** iOS 26 form/section headers use title case; legacy all-caps headers look out of date.

## 4. Color & contrast

- **Don't carry meaning by color alone.** Pair color with shape, label, or symbol so users with color-vision differences or in high-contrast mode don't lose information.
  - Accessibility > [Differentiate without color alone](https://developer.apple.com/documentation/Accessibility/configuring-accessibility-declarations#Read-accessibility-feature-device-family-compatibility)
- **Sufficient contrast.** Default text on default backgrounds: fine. Custom palettes need real contrast checks (Xcode's Accessibility Inspector has a contrast calculator).
- **Adapt to Dark Mode.** Use semantic colors (`Color.primary`, `.secondary`, `.label`, `.systemBackground`) so light/dark switches automatically. Hard-coded RGB hex values won't.
- **Respects `Increase Contrast`** and `Reduce Transparency` accessibility settings.

## 5. Materials & Liquid Glass (iOS 26)

- **Glass on the *functional* layer only.** Tab bars, toolbars, navigation chrome, sidebars — yes. App background, content cards, list rows — no.
  - HIG > [Materials > Liquid Glass](https://developer.apple.com/design/human-interface-guidelines/materials)
  - *"Don't use Liquid Glass in the content layer."*
- **Standard system components inherit glass for free.** If the screen uses `NavigationStack`, `TabView`, `.toolbar`, it's already Liquid Glass. Custom backgrounds *added* to these (e.g., `.background(.ultraThinMaterial)` on a toolbar) usually fight the system effect — remove them.
- **Custom glass: sparingly.** `.glassEffect(...)` is fine on a single hero control; using it on every card is overuse.
- **Regular vs. clear variant.**
  - *Regular* — default; blurs and adjusts luminosity for legibility. Use for alerts, sidebars, popovers, anything text-heavy.
  - *Clear* — highly translucent; use only over visually rich backgrounds (photos, video). Over bright content, add a 35% dark dimming layer for legibility.
- **Container before stack.** Multiple glass elements close together should sit inside a `GlassEffectContainer` (SwiftUI) / `UIGlassContainerEffect` (UIKit). Containers batch the rendering and enable merge/morph; loose glass siblings cost more GPU and don't blend.
- **Color sparingly.** A tint on one primary action (Done, Send) is right; tinting every toolbar item is wrong.
  - HIG > [Color > Liquid Glass color](https://developer.apple.com/design/human-interface-guidelines/color)

## 6. Components: pick the right one

- **Sheet vs. alert vs. action sheet vs. popover vs. full-screen cover:**
  - **Sheet** — scoped task related to current context (compose, edit, pick). Default modality.
  - **Alert** — unexpected/urgent: a problem, a destructive confirm, an error. Title short, message brief, ≤ 2 actions when possible.
  - **Action sheet (confirmation dialog)** — choices stemming from a user-initiated action ("you tapped Cancel — delete or save?"). Not for novel info.
  - **Popover** — contextual on iPadOS; rarely the right answer on compact iPhone.
  - **Full-screen cover** — only when the task genuinely takes over (camera, immersive onboarding, fullscreen video). Don't use it for things that could be a sheet.
  - HIG > [Modality](https://developer.apple.com/design/human-interface-guidelines/modality), [Sheets](https://developer.apple.com/design/human-interface-guidelines/sheets), [Alerts](https://developer.apple.com/design/human-interface-guidelines/alerts), [Action sheets](https://developer.apple.com/design/human-interface-guidelines/action-sheets)
- **Buttons:**
  - Use system button styles (`.borderedProminent`, `.bordered`, `.glass`, `.glassProminent`) rather than custom-painted backgrounds. They pick up Liquid Glass, accent color, accessibility settings for free.
  - Reserve one prominent button per screen for the primary action.
- **Lists & forms:** Use SwiftUI `List` with `.listStyle(.insetGrouped)` / `Form` — they pick up iOS 26's larger row heights and increased corner radii automatically. Custom rolled VStacks miss these.

## 7. Icons & SF Symbols

- **Prefer SF Symbols** over custom artwork wherever a system symbol fits. They auto-scale with Dynamic Type, respect rendering modes, and ship with appropriate semantic colors.
  - HIG > [SF Symbols](https://developer.apple.com/design/human-interface-guidelines/sf-symbols)
- **Rendering modes:** monochrome (default), hierarchical (depth with one color), palette (multi-color you control), multicolor (system-defined). Pick deliberately, don't mix arbitrarily.
- **Filled vs. outline:** tab bars and primary chrome use filled symbols on iOS for visual weight; inline content can use outline.
- **Don't use SF Symbols in your app icon or logo** — Apple's license forbids it.

## 8. Motion & feedback

- **Standard transitions for standard navigation** (push, present sheet). Custom transitions on common patterns confuse muscle memory.
- **Respect Reduce Motion.** Heavy parallax, custom physics, or auto-playing video must check `@Environment(\.accessibilityReduceMotion)` and degrade gracefully.
- **Haptics for confirmation, not decoration.** A haptic on success is great; a haptic on every tap is annoying.

## 9. Empty / loading / error states

- **Empty states should teach.** Don't just say "No items" — explain what would go here and how to add the first one (typically a button or arrow to the affordance).
- **Loading: skeleton or `ProgressView`, not a blank screen.** First-load empty content is indistinguishable from "no data" without a loading indicator.
- **Errors: actionable.** *"Choose a password with at least 8 characters"* beats *"Invalid password."* Display the error next to its cause, not in an alert pulled out of context.

## 10. Onboarding & writing

- **Be terse.** iOS UI copy is short, sentence-case, verb-first ("Send", "Save Draft"), no "Let's…!" voice.
- **Don't onboard if the app is obvious.** A blank-state tooltip > a 4-screen tour for most apps.
- **Permission prompts: ask in context.** Request a permission *when the feature that needs it is tapped*, with a pre-prompt explaining why if the prompt itself isn't self-evident.

## How to assemble a finding

```
### N. <Issue> — <severity>
**What:** <observable problem in the artifact, quoted/described>
**Why:** <HIG rule, with citation URL>
**Fix:** <concrete change — code-level or design-level>
```

Severities:
- **Critical** — fails accessibility, breaks at AX sizes, blocks task completion, ships destructive action without confirmation.
- **Major** — violates a clear platform convention users will feel (wrong modality, hidden tab bar, custom back button, glass in content layer, hard-coded sizes).
- **Minor** — polish: spacing, icon choice, copy tone, missing haptic.
