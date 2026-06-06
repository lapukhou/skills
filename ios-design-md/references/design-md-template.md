---
version: alpha
name: Reference iOS
description: Reference iOS design system — semantic, Dynamic Type-first, lint-compatible
platform: ios
minTarget: "iOS 26"

# ─────────────────────────────────────────────────────────────────────────────
# COLORS — semantic-first. Light values are the token values; *-dark companions
# pair into one Asset Catalog colorset (Any/Dark + optional High-Contrast / P3).
# ─────────────────────────────────────────────────────────────────────────────
colors:
  # Content (label tiers ~ UIColor.label / secondaryLabel / tertiaryLabel)
  label: "#000000"
  label-dark: "#FFFFFF"
  secondary-label: "#3C3C43"
  secondary-label-dark: "#EBEBF5"
  tertiary-label: "#3C3C43"
  tertiary-label-dark: "#EBEBF5"
  # Backgrounds (tiered ~ systemBackground / secondary / tertiary)
  system-background: "#FFFFFF"
  system-background-dark: "#000000"
  secondary-system-background: "#F2F2F7"
  secondary-system-background-dark: "#1C1C1E"
  tertiary-system-background: "#FFFFFF"
  tertiary-system-background-dark: "#2C2C2E"
  # Fills / separators / grays
  separator: "#3C3C43"
  system-gray: "#8E8E93"
  system-gray-5: "#E5E5EA"
  # Brand / interaction
  accent: "#0A84FF"
  on-accent: "#FFFFFF"
  # Semantic status
  error: "#FF3B30"
  on-error: "#FFFFFF"

# ─────────────────────────────────────────────────────────────────────────────
# TYPOGRAPHY — mapped to Dynamic Type text styles. fontSize is the default at the
# .large content size; the system scales it. `textStyle` and `fontDesign` are
# iOS extensions (accepted as unknown typography fields).
# ─────────────────────────────────────────────────────────────────────────────
typography:
  large-title:
    fontFamily: SF Pro
    fontDesign: default        # default | rounded | serif | monospaced
    textStyle: largeTitle      # Dynamic Type role
    fontSize: 34px
    fontWeight: 400
    lineHeight: 41px
  title-1:
    fontFamily: SF Pro
    textStyle: title1
    fontSize: 28px
    fontWeight: 400
    lineHeight: 34px
  headline:
    fontFamily: SF Pro
    textStyle: headline
    fontSize: 17px
    fontWeight: 600
    lineHeight: 22px
  body:
    fontFamily: SF Pro
    textStyle: body
    fontSize: 17px
    fontWeight: 400
    lineHeight: 22px
  callout:
    fontFamily: SF Pro
    textStyle: callout
    fontSize: 16px
    fontWeight: 400
    lineHeight: 21px
  footnote:
    fontFamily: SF Pro
    textStyle: footnote
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
  caption-1:
    fontFamily: SF Pro
    textStyle: caption1
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px

# ─────────────────────────────────────────────────────────────────────────────
# SPACING — in points, 8pt base grid.
# ─────────────────────────────────────────────────────────────────────────────
spacing:
  base: 8px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  screen-margin: 16px          # ~ root view layout margin
  list-inset: 20px

# ─────────────────────────────────────────────────────────────────────────────
# ROUNDED — continuous corners (squircle) by default. `cornerStyle` is an
# iOS extension; maps to RoundedCornerStyle.continuous.
# ─────────────────────────────────────────────────────────────────────────────
rounded:
  sm: 6px
  md: 10px
  lg: 16px
  capsule: 9999px

# Corner style lives outside `rounded` because that group only accepts
# dimensions. `shapes` is an iOS extension; maps to RoundedCornerStyle.continuous.
shapes:
  cornerStyle: continuous        # continuous (squircle) | circular
  concentric: true               # inner radius < container radius

# ─────────────────────────────────────────────────────────────────────────────
# COMPONENTS — iOS-specific properties (cornerStyle, material, controlSize,
# minHitTarget, feedback, symbol) are accepted with a lint warning.
# ─────────────────────────────────────────────────────────────────────────────
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    typography: "{typography.headline}"
    rounded: "{rounded.capsule}"
    cornerStyle: continuous
    minHitTarget: 44px
    controlSize: regular       # mini | small | regular | large
    height: 50px
    feedback: impact.medium    # see haptics block
  button-primary-pressed:
    backgroundColor: "{colors.accent}"   # apply opacity in prose
  button-glass:
    material: regular-glass    # maps to .glass / Glass.regular
    textColor: "{colors.label}"
    rounded: "{rounded.capsule}"
    cornerStyle: continuous
  list-row:
    backgroundColor: "{colors.secondary-system-background}"
    textColor: "{colors.label}"
    typography: "{typography.body}"
    padding: 16px
    minHitTarget: 44px
  card-elevated:
    material: thick            # .thickMaterial
    rounded: "{rounded.lg}"
    cornerStyle: continuous
    padding: 16px
  input-field:
    backgroundColor: "{colors.secondary-system-background}"
    textColor: "{colors.label}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    cornerStyle: continuous
    padding: 12px
    height: 44px

# ─────────────────────────────────────────────────────────────────────────────
# SWIFTUI — capability snapshot, stamped by the mandatory probe (all UI families,
# Liquid Glass included). verifiedVia: xcode-mcp | web | model-knowledge(!).
# Each capability carries `since:`; reconcile with `minTarget` (default iOS 26) —
# nothing newer than the target is used unconditionally. `discovered[]` holds
# post-baseline/post-WWDC finds. Reuse this snapshot only if verifiedOn is within
# cacheTtlDays; re-probe otherwise and at release boundaries.
# ─────────────────────────────────────────────────────────────────────────────
swiftui:
  verifiedVia: xcode-mcp
  verifiedOn: "2026-06-06"
  cacheTtlDays: 14
  latestKnownOS: "iOS 26"          # read from docs, not assumed
  capabilities:
    liquidGlass:
      - { api: glassEffect, since: "iOS 26" }
      - { api: glass.regular, since: "iOS 26" }
      - { api: glass.clear, since: "iOS 26" }
      - { api: glass.interactive, since: "iOS 26" }
      - { api: glass.tint, since: "iOS 26" }
      - { api: glassEffectContainer, since: "iOS 26" }
      - { api: glassEffectID, since: "iOS 26" }
      - { api: glassEffectUnion, since: "iOS 26" }
      - { api: glassEffectTransition.matchedGeometry, since: "iOS 26" }
      - { api: glassEffectTransition.materialize, since: "iOS 26" }
      - { api: buttonStyle.glass, since: "iOS 26" }
      - { api: buttonStyle.glassProminent, since: "iOS 26" }
    navigation:
      - { api: NavigationStack, since: "iOS 16" }
      - { api: Tab(role:), since: "iOS 18" }
      - { api: tabViewStyle.sidebarAdaptable, since: "iOS 18" }
      - { api: tabBarMinimizeBehavior, since: "iOS 26" }
    toolbars:
      - { api: ToolbarItem.placement, since: "iOS 14" }
      - { api: ToolbarSpacer, since: "iOS 26" }
      - { api: toolbarBackground, since: "iOS 16" }
    buttons:
      - { api: buttonStyle.borderedProminent, since: "iOS 15" }
      - { api: controlSize, since: "iOS 15" }
      - { api: buttonBorderShape, since: "iOS 15" }
    search:
      - { api: searchable.placement, since: "iOS 15" }
      - { api: searchToolbarBehavior, since: "iOS 26" }
    presentations:
      - { api: presentationDetents, since: "iOS 16" }
      - { api: presentationBackground, since: "iOS 16.4" }
    lists:
      - { api: swipeActions, since: "iOS 15" }
      - { api: contentMargins, since: "iOS 17" }
      - { api: scrollEdgeEffectStyle, since: "iOS 26" }
  discovered: []                   # new/post-WWDC APIs beyond the baseline
  reduceTransparencyFallback: required

# ─────────────────────────────────────────────────────────────────────────────
# MOTION — spring-first. bounce: 0 = critically damped, 1 = undamped oscillation.
# Maps to SwiftUI Animation.smooth / .snappy / .bouncy / .spring(duration:bounce:).
# ─────────────────────────────────────────────────────────────────────────────
motion:
  policy: spring-first         # spring-first | easing-first | system-only
  presets:
    standard:                  # Animation.smooth(duration:)
      type: spring
      duration: 0.5
      bounce: 0.0
    emphasized:                # Animation.bouncy
      type: spring
      duration: 0.5
      bounce: 0.3
    quick:                     # Animation.snappy
      type: spring
      duration: 0.35
      bounce: 0.15
    interactive:               # Animation.interactiveSpring (gesture-driven)
      type: interactiveSpring
    utility:                   # easeInOut for non-kinetic changes (fade/color)
      type: easeInOut
      duration: 0.25
  transitions:
    navigation: system         # push/pop — do not override
    sheet: system              # presentation — do not override
    glass-morph: matchedGeometry   # inside GlassEffectContainer; else materialize
  reduceMotionFallback: crossFade

# ─────────────────────────────────────────────────────────────────────────────
# HAPTICS — semantic events mapped to the closed system feedback set.
# Maps to SwiftUI .sensoryFeedback(_:trigger:) / UIFeedbackGenerator.
# ─────────────────────────────────────────────────────────────────────────────
haptics:
  policy: restrained           # restrained | expressive | system-only
  events:
    selection-change: selection
    primary-action: impact.medium
    toggle-on: impact.light
    success: success
    warning: warning
    error: error
    refresh-start: impact.light
  doNotFire:
    - scrolling
    - every-keystroke
    - repeated-rapid-events
    - controls-with-automatic-haptics   # toggle / slider / picker

# ─────────────────────────────────────────────────────────────────────────────
# ICONS — SF Symbols. Described by role, rendering mode, weight, scale —
# not pixel sizes. weightSync keeps symbol weight equal to adjacent text.
# ─────────────────────────────────────────────────────────────────────────────
icons:
  library: sf-symbols          # sf-symbols | custom-symbols | mixed
  defaultRenderingMode: hierarchical   # monochrome | hierarchical | palette | multicolor
  defaultScale: medium         # small | medium | large
  weightSync: true
  roles:
    nav:
      renderingMode: monochrome
      scale: large
      variant: fill
      color: "{colors.accent}"
    inline:
      renderingMode: monochrome
      scale: medium
      weight: regular
      color: "{colors.secondary-label}"
    status:
      renderingMode: hierarchical
      scale: medium
      color: "{colors.label}"
    emphasis:
      renderingMode: palette
      palette: ["{colors.accent}", "{colors.system-gray}"]
  variableValue: true          # progress 0…1 (wifi / signal / volume)
  customSymbols:
    template: version-4
    annotated: true

# ─────────────────────────────────────────────────────────────────────────────
# ACCESSIBILITY — constraints every other token must satisfy. Machine-readable
# gates plus required reactions to system settings.
# ─────────────────────────────────────────────────────────────────────────────
accessibility:
  contrast:
    standard: 4.5              # WCAG AA, normal text (lint-checked)
    largeText: 3.0            # >=17pt bold / >=20pt regular
    nonText: 3.0             # icons, control borders
    target: AA               # AA | AAA
  hitTarget:
    min: 44px
  dynamicType:
    supportAccessibilitySizes: true
    maxTestedSize: accessibility5
    reflowAtLargeSizes: true
  respectsSystemSettings:
    reduceMotion: true        # accessibilityReduceMotion -> crossFade
    reduceTransparency: true  # accessibilityReduceTransparency -> opaque fallback
    boldText: true            # legibilityWeight (.bold)
    differentiateWithoutColor: true
    increaseContrast: true
    invertColors: protectMedia  # accessibilityIgnoresInvertColors on media
    showButtonShapes: true
  semantics:
    iconLabels: required        # accessibilityLabel on icon buttons
    decorativeHidden: true
    groupRelatedElements: true
---

# Reference iOS

A reference DESIGN.md for an iOS product. Token values are the normative source
of truth; the prose explains how to apply them. This file stays compatible with
the `@google/design.md` linter: iOS-specific sections and keys are preserved or
accepted (some component properties produce warnings, not errors).

## Overview

> Brand & Style

Describe the product personality, tone, and the emotional response the UI should
evoke. State the platform posture explicitly: how closely the app follows native
iOS patterns versus custom expression, the minimum iOS version, and the
light/dark strategy. This section is the fallback context an agent uses when no
specific token or rule applies.

This reference system is **native-leaning and restrained**: it builds on system
semantic colors, Dynamic Type, SF Symbols, and standard materials, adding custom
expression only through the accent color and a small set of signature components.

## Colors

The palette is **semantic-first**. Colors are chosen by role (`label`,
`secondary-label`, `system-background` tiers, `separator`, `accent`), not by
fixed value, so they adapt automatically to Dark Mode and increased-contrast
settings.

- **Label tiers** carry content text from primary to tertiary emphasis.
- **Background tiers** layer surfaces: `system-background` is the base,
  `secondary-` and `tertiary-` sit progressively on top.
- **Accent (#0A84FF)** is the single interaction driver (tint), reserved for the
  most important action and key highlights.
- **Error (#FF3B30)** is a status color and must never be the only signal of a
  state (pair it with a glyph or text).

Each token and its `*-dark` companion map to one Asset Catalog colorset (Any +
Dark, plus optional High-Contrast and Display P3 variants). The sRGB hex is the
fallback value; richer variants live in the asset.

## Typography

Typography is **Dynamic Type-first**. Levels map to system text styles
(`largeTitle`, `title1`, `headline`, `body`, `callout`, `footnote`, `caption1`),
so text scales with the user's preferred size. The `fontSize` in each token is
the default at the `.large` content size, not a fixed value.

- The system font (**SF Pro**) is the default; `fontDesign` selects the variant
  (`default`, `rounded`, `serif` = New York, `monospaced`).
- Custom fonts must scale with Dynamic Type (via `UIFontMetrics` /
  `Font.custom(_:size:relativeTo:)`); never ship a fixed-size custom font.
- Keep two font weights per screen at most; rely on size and weight (not color)
  for hierarchy.

## Layout

> Layout & Spacing

Layout uses an **8pt base grid** in points (not pixels). Content respects the
safe area and standard layout margins (≈16pt at the screen edge). Related items
are grouped into cards or list sections with consistent internal padding.

- Use `screen-margin` for the leading/trailing inset of full-width content.
- Use `list-inset` for grouped list row content.
- Prefer system spacing and `safeAreaInset` / `contentMargins` over hard-coded
  offsets; let content reflow rather than truncate.

## Elevation & Depth

Depth is conveyed through **materials and background tiers**, not heavy shadows.

- **Tiered backgrounds** establish base hierarchy (`system-background` ->
  `secondary` -> `tertiary`).
- **Materials** (`.ultraThinMaterial` … `.thickMaterial`) and **Liquid Glass**
  (`glassEffect`, `Glass.regular` / `.clear`, `GlassEffectContainer`) layer
  translucent surfaces above content.
- Shadows, if used at all, are soft and subtle — for separating a floating
  surface, never for decoration.
- Every translucent surface needs an opaque fallback for Reduce Transparency.

## Shapes

The shape language uses **continuous corners** (squircles) by default
(`RoundedCornerStyle.continuous`).

- **Capsule** for primary buttons and search fields.
- **`rounded.md` / `rounded.lg`** for inputs and cards.
- Nested elements use **concentric** radii (an inner radius smaller than its
  container's) so corners stay visually parallel.
- Don't mix circular and continuous corner styles in the same view.

## Components

Component atoms compose the tokens above. Common types: buttons (primary,
glass, plain), list rows, cards, inputs, controls.

- **Buttons** map to system styles: prominent (`borderedProminent`), bordered,
  glass (`.glass` / `.glassProminent`), or plain. Primary actions use the accent
  fill; glass buttons integrate with translucent contexts.
- **Hit target**: every interactive element has a ≥44×44pt tap area, even when
  the visual is smaller (expand with padding / `contentShape`).
- **States** (pressed, disabled, selected) are separate component entries with a
  related key; express pressed as an opacity/tint change in prose.
- **Control sizes** (`mini`/`small`/`regular`/`large`) scale a component as a
  whole.

## Do's and Don'ts

- Do use the accent color for the single most important action per screen.
- Do build on semantic colors so the UI adapts to Dark Mode and contrast.
- Do keep tap targets ≥44pt regardless of visual size.
- Do maintain WCAG AA contrast (4.5:1 for normal text).
- Don't hard-code colors, font sizes, or pixel dimensions.
- Don't convey meaning through color, motion, or weight alone.
- Don't mix rounded and sharp corners in the same view.

## Motion & Feedback

Motion and haptics are the product's "physics": they confirm state changes and
give a sense of direct manipulation rather than carrying new information. Both
layers are supplementary and restrained.

### Motion

**Springs, not durations.** Base motion uses SwiftUI spring animations
(`smooth`, `snappy`, `bouncy`, `spring(duration:bounce:)`), which preserve
velocity across overlapping changes and feel physical. Duration curves
(`easeInOut`) are reserved for non-kinetic changes — opacity, color, simple fade.

- **standard** (`smooth`, ~0.5s, bounce 0): the workhorse — reveal, reorder,
  layout change.
- **quick** (`snappy`, ~0.35s, bounce 0.15): control responses and small state
  changes; responsive without wobble.
- **emphasized** (`bouncy`, bounce 0.3): rare accent appearances (success, a new
  object). Use sparingly — excess bounce looks cheap.
- **interactive** (`interactiveSpring`): anything that follows the finger —
  drags, swipes, interactive dismissals; the animation picks up gesture velocity.

**Transitions.** Don't override system navigation transitions (push/pop, sheet
presentation) — they are part of the platform model and user expectations. For
custom Liquid Glass elements, morph inside a `GlassEffectContainer`:
`matchedGeometry` for nearby shapes, `materialize` for shapes appearing or
disappearing on their own.

**Budget.** One meaningful motion per state change. Don't animate scroll content,
don't run decorative loops, don't stack conflicting springs on one property.

### Feedback (Haptics)

**Semantics, not strength.** Haptics are chosen by event meaning from the closed
system set, not by "vibration intensity":

- `selection` — a control's value is changing (segment switch, manual picker).
- `impact.light/.medium/.heavy` — collision/commit: primary action firing,
  snapping into place, reaching an edge.
- `success` / `warning` / `error` — the outcome of an operation.

**Restraint is the main rule.** Rely on the automatic haptics of system controls
by default, and add explicit points only where they add meaning. Haptics always
accompany a visible state change — never the only signal. Don't fire on
scrolling, on every keystroke, on repeated rapid events, or on top of controls
that already play haptics (toggle, slider, picker) — that produces a double tap.

Custom haptic patterns (Core Haptics / AHAP) are only for a product's signature
feel — games, premium micro-interactions — and are not the default.

### Accessibility (motion)

- **Reduce Motion**: replace moves and scales with a cross-fade; keep critical
  navigation but drop parallax and kinetics.
- **Haptics respect system settings** and don't play on every device — the UI
  must be fully understandable without them.
- Motion must not be the only carrier of meaning (also encode it as state,
  color, or text).

### Do's and Don'ts (motion & feedback)

- Do use springs for anything kinetic; easing only for fade/color.
- Do fire one haptic per semantic event, always with a visual trigger.
- Do respect Reduce Motion and system haptic settings.
- Don't override system push/sheet transitions without a reason.
- Don't vibrate on scroll, on every keystroke, or over auto-haptic controls.
- Don't overuse Liquid Glass morphing — it is performance-expensive.

## Iconography

Iconography is built on **SF Symbols** — a system library whose symbols behave
like glyphs of the San Francisco font: they inherit the weight and scale of
adjacent text, align to the baseline, and adapt to Dynamic Type, Dark Mode, and
vibrancy. Icons are described by role, rendering mode, weight, and scale — not by
pixel size.

### Rendering modes

A symbol has no intrinsic color — by default it's tinted with the foreground
color. Choose the mode by task:

- **monochrome** — a single foreground color. The base for navigation and inline
  icons; maximally neutral and predictable.
- **hierarchical** — one hue at varying opacity across layers; adds depth while
  staying monochromatic. Good for status and dense interfaces.
- **palette** — several explicit colors per layer (via `foregroundStyle` with
  2–3 styles). For accent, semantically colored icons.
- **multicolor** — the symbol's own intrinsic colors (warnings, weather, brands).
  Use sparingly, where color carries meaning.

Since iOS 16+ symbols don't default to monochrome (many are hierarchical); if you
need a strictly single-color look, set it explicitly.

### Weight & scale

- **Weight** is synced with the weight of adjacent text (`weightSync: true`): an
  icon next to `headline` (semibold) is semibold; next to `body` it's regular.
  This keeps the line optically balanced.
- **Scale** (`small`/`medium`/`large`) is a relative size within the line, not an
  absolute pixel. `large` for standalone navigation icons and prominent accents;
  `medium` is the default; `small` for dense lists and secondary labels.
- Inline icons inherit Dynamic Type and grow with the text — no separate size.

### Variants

Use a symbol's design variants to convey state while keeping one visual language:
`fill` for selected/active (tab bars default to `fill`), `slash` for
unavailable/off, `circle`/`square` for enclosed actions. If a symbol lacks a
variant, the system uses the base symbol.

### Variable value

For quantities with progress (signal, volume, charge, loading), use variable
rendering: one image reflects a 0…1 value by highlighting layers, instead of a
set of separate icons.

### Custom symbols

Author custom icons as symbol templates (exported from the SF Symbols app,
template version 4): they then get the same weights, scales, text alignment, and
Dark Mode adaptation. For non-monochrome modes, annotate the layers
(hierarchical/multicolor), keeping the same number of paths across variants.

### Do's and Don'ts (icons)

- Do prefer system SF Symbols over custom rasters — they're adaptive.
- Do sync icon weight with text weight; set scale, not pixels.
- Do use system/semantic colors so icons adapt to Dark Mode and high contrast.
- Do use `fill` for the selected state and `slash` for unavailable.
- Don't mix rendering modes in one set without reason.
- Don't hard-code icon size in pixels instead of scale/Dynamic Type.
- Don't use multicolor where color carries no meaning.

## Accessibility

Accessibility is not a separate screen but a set of constraints every token above
must satisfy: colors pass contrast, typography survives large sizes, motion and
transparency fall back per system settings. The interface must stay fully
understandable and usable under any combination of accessibility settings.

### Contrast

- Text contrast ≥ 4.5:1 (WCAG AA); large text (≥17pt bold / ≥20pt regular) ≥ 3:1.
  Icons and control borders ≥ 3:1.
- Contrast is auto-checked by the `@google/design.md` linter on component
  `backgroundColor`/`textColor` pairs — a safety gate, not a substitute for the
  design decision.
- System semantic colors already satisfy contrast in both themes; for custom
  colors add High-Contrast variants in the Asset Catalog (Increase Contrast).

### Touch targets

The minimum tap area is 44×44pt, even when the icon is visually smaller (expand
the hit area with padding / `contentShape`). Don't place interactive elements
edge-to-edge.

### Dynamic Type

- Support the full range up to accessibility sizes (`.accessibility1` …
  `.accessibility5`); test layouts at AX5.
- At large sizes text **reflows** (wrap, vertical stacking) rather than truncating
  or force-scaling. Scale text-related spacing with `@ScaledMetric`.
- No fixed heights on text-bearing containers.

### System settings (required reactions)

- **Reduce Motion** — replace moves/scales with a cross-fade; drop parallax and
  kinetics.
- **Reduce Transparency** — fall Liquid Glass / materials back to an opaque fill
  (tiered background), preserving contrast.
- **Bold Text** — respect `legibilityWeight`; don't rely on thin weights as the
  only hierarchy carrier.
- **Differentiate Without Color** — always duplicate state/meaning with shape,
  glyph, or text; color is never the only channel (error ≠ "just red").
- **Increase Contrast** — supply high-contrast color variants.
- **Smart Invert** — mark photos, video, and meaningful icons as
  non-inverting (`accessibilityIgnoresInvertColors`).
- **Show Button Shapes** — give text buttons a visible shape/underline.

### Semantics (VoiceOver)

- Give every icon button a meaningful `accessibilityLabel` (the action, not
  "icon"; omit "button" — the trait already says so).
- Hide purely decorative graphics from assistive technologies.
- Group related elements into one accessibility element with a sensible reading
  order.

### Do's and Don'ts (accessibility)

- Do design on semantic colors — they adapt to Dark Mode and contrast.
- Do test at AX5 and under every system accessibility flag.
- Do duplicate color with a second channel (shape/text/glyph).
- Do keep the tap area ≥44pt regardless of visual size.
- Don't tie meaning to color alone, motion alone, or weight alone.
- Don't fix heights or truncate text at large Dynamic Type.
- Don't leave transparency/glass without an opaque fallback.
