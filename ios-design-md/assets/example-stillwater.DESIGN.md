---
version: alpha
platform: ios
minimumOS: "26.0"
name: Stillwater
description: A calm breathing & meditation app for iPhone. Liquid Glass era.
appearance: [light, dark]
# App-wide tint (the global accent). Drives prominent controls, selected tabs, links.
tintColor: "{colors.accent}"

# ─────────────────────────────────────────────────────────────────────────────
# COLORS
# Two kinds of tokens:
#   1. system: <name>  → resolves to a UIColor/Color semantic color. PREFERRED for
#      anything structural (labels, separators, backgrounds). Adapts to light/dark,
#      Increased Contrast, and vibrancy automatically. Never hard-code its value.
#   2. light/dark pair → a custom Color Set. ALWAYS define both, even though this
#      app primarily ships light — Liquid Glass adapts foreground/background per
#      appearance. Optionally add lightHC/darkHC for the Increase Contrast setting.
#   colorSpace defaults to display-p3 (wide gamut); use srgb to pin it.
# ─────────────────────────────────────────────────────────────────────────────
colors:
  # Custom brand colors (Color Sets)
  accent:
    light: "#2E7D6B"          # Pondweed — calm teal-green
    dark:  "#5FD3B8"
    lightHC: "#1E5E50"        # Increase Contrast variants
    darkHC:  "#7FE6CC"
  accent-quiet:               # low-energy fill for resting / unselected states
    light: "#DCEFEA"
    dark:  "#16302A"
  warning:
    light: "#935B25"          # darkened from #B8722E → ≥4.5:1 on light bg (HIG contrast)
    dark:  "#E0A35F"

  # Structural colors — references to system semantic colors. The implementation
  # maps these straight onto Color.label / Color(.systemBackground) etc.
  label:            { system: label }
  label-secondary:  { system: secondaryLabel }
  label-tertiary:   { system: tertiaryLabel }
  separator:        { system: separator }
  fill-quaternary:  { system: quaternarySystemFill }
  # Backgrounds: this app uses the GROUPED set (it is List/Form-driven).
  bg:               { system: systemGroupedBackground }
  bg-surface:       { system: secondarySystemGroupedBackground }
  bg-surface-raised: { system: tertiarySystemGroupedBackground }

# ─────────────────────────────────────────────────────────────────────────────
# TYPOGRAPHY
# A token = a Dynamic Type text style + optional overrides. The DEFAULT point size
# at the Large content size is shown in a comment for reference only — it is NOT
# normative. Text scales with the user's setting (xSmall…AX5); do not hard-code px.
#   textStyle: largeTitle|title|title2|title3|headline|body|callout|subheadline|
#              footnote|caption|caption2
#   weight:    ultraLight…black  (overrides the style's default weight)
#   design:    default|rounded|serif|monospaced  (SF Pro / SF Pro Rounded / NY / SF Mono)
#   features:  [monospacedDigit, ...]   tracking: <pt>
# Source for default sizes: HIG › Typography › Specifications (Large).
# ─────────────────────────────────────────────────────────────────────────────
typography:
  display:
    textStyle: largeTitle      # 34 / 41 pt, emphasized = Bold
    weight: bold
    design: rounded            # soft voice to match rounded UI shapes
  title:
    textStyle: title2          # 22 / 28 pt
    weight: semibold
    design: rounded
  heading:
    textStyle: headline        # 17 / 22 pt, Semibold by default
  body:
    textStyle: body            # 17 / 22 pt
  secondary:
    textStyle: subheadline     # 15 / 20 pt
  caption:
    textStyle: caption         # 12 / 16 pt
  timer:                       # the big breath countdown
    textStyle: largeTitle      # scales from 34 pt
    weight: medium
    design: rounded
    features: [monospacedDigit] # digits don't jitter as they tick

# ─────────────────────────────────────────────────────────────────────────────
# SPACING — points, on an 8pt rhythm. `margin` is the screen layout margin.
# `hairline` is a true 1px divider (≈0.33pt @3x), distinct from the 8pt grid.
# ─────────────────────────────────────────────────────────────────────────────
spacing:
  xs: 4pt
  sm: 8pt
  md: 16pt
  lg: 24pt
  xl: 40pt
  margin: 20pt
  hairline: 0.5pt

# ─────────────────────────────────────────────────────────────────────────────
# RADIUS — iOS corners are CONTINUOUS (squircle) unless stated. `capsule` = fully
# rounded pill (height-driven, no fixed radius). Nest concentrically: an inner
# radius should equal outer radius minus the padding between them.
# ─────────────────────────────────────────────────────────────────────────────
radius:
  sm:      { value: 10pt, style: continuous }
  md:      { value: 16pt, style: continuous }
  lg:      { value: 26pt, style: continuous }   # cards
  capsule: { style: capsule }

# ─────────────────────────────────────────────────────────────────────────────
# MATERIALS — replaces web "Elevation". Glass is the FUNCTIONAL layer (bars,
# controls, sheets) and is applied by system components automatically; do not put
# it in the content layer. Standard materials create depth WITHIN content.
#   glass:   regular | clear        standard: ultraThin | thin | regular | thick
# clear glass over bright media needs a 35% dim layer (see HIG › Materials).
# ─────────────────────────────────────────────────────────────────────────────
materials:
  bar: glass-regular          # nav bar / tab bar / toolbar — system-provided
  sheet: glass-regular
  card: thin                  # standard material for content cards
  scrim-over-media: glass-clear  # breathing video background; add 35% dim

# ─────────────────────────────────────────────────────────────────────────────
# SYMBOLS — SF Symbols defaults for the app. Match symbol weight to adjacent text
# weight; size via scale (relative to cap height), not fixed pt, so it tracks
# Dynamic Type. Since iOS 16 the default mode is the symbol's preferred mode.
#   mode: monochrome | hierarchical | palette | multicolor
# ─────────────────────────────────────────────────────────────────────────────
symbols:
  defaultMode: hierarchical
  defaultWeight: medium       # pairs with body/headline text
  defaultScale: medium
  accentMode: palette         # accent symbols: [accent, accent-quiet]

# ─────────────────────────────────────────────────────────────────────────────
# MOTION — spring-first, like the system. Honor Reduce Motion: when on, swap to a
# cross-fade and drop the breathing-orb pulse to a static state.
# ─────────────────────────────────────────────────────────────────────────────
motion:
  default:        { spring: { response: 0.40, dampingFraction: 0.86 } }
  emphasized:     { spring: { response: 0.55, dampingFraction: 0.72 } }
  reduceMotion:   { type: easeInOut, duration: 0.2 }   # fallback when RM is on

# ─────────────────────────────────────────────────────────────────────────────
# HAPTICS — there is no web equivalent. Names map to UIFeedbackGenerator styles.
# ─────────────────────────────────────────────────────────────────────────────
haptics:
  inhalePeak: impactSoft
  exhaleEnd: impactLight
  sessionComplete: notificationSuccess
  selection: selection

# ─────────────────────────────────────────────────────────────────────────────
# COMPONENTS
# iOS components are mostly system-provided; you style via buttonStyle / tint /
# controlSize, not raw CSS. STATES are highlighted / disabled / selected — there
# is NO hover on touch. minHitTarget is the 44pt accessibility floor.
# ─────────────────────────────────────────────────────────────────────────────
components:
  button-primary:
    style: borderedProminent     # the single most-likely action per screen
    tint: "{colors.accent}"
    controlSize: large
    typography: "{typography.heading}"
    minHitTarget: 44pt
  button-secondary:
    style: bordered
    tint: "{colors.accent}"
    controlSize: large
  button-quiet:
    style: plain
    tint: "{colors.accent}"
  # Floating "Begin session" control over the breathing video → Liquid Glass.
  button-glass:
    style: glassProminent
    tint: "{colors.accent}"
    shape: "{radius.capsule}"
  nav-bar:
    material: "{materials.bar}"
    titleDisplayMode: large      # large title collapses to inline on scroll
    tint: "{colors.accent}"
  tab-bar:
    material: "{materials.bar}"
    tint: "{colors.accent}"      # selected item picks up accent
  list:
    style: insetGrouped
    background: "{colors.bg}"
    rowBackground: "{colors.bg-surface}"
    separator: "{colors.separator}"
  card:
    material: "{materials.card}"
    background: "{colors.bg-surface}"
    rounded: "{radius.lg}"
    padding: "{spacing.md}"
---

# Stillwater

## Overview

Stillwater is a breathing and meditation companion for iPhone. The personality is
**calm, unhurried, and trustworthy** — closer to a well-made physical object than to
a "wellness dashboard." Density is low: one idea per screen, generous negative space,
slow spring motion. The product should feel like it is breathing *with* the user.

Because this is the Liquid Glass era (iOS 26), the design leans on the system rather
than fighting it: standard bars, sheets, and controls adopt Liquid Glass automatically,
and content sits in a quiet grouped-background layer beneath that functional glass.
When a rule or token doesn't cover a case, bias toward the most restful, most standard
iOS option.

## Colors

The palette is mostly **system semantic colors** so the app adapts to light, dark, and
Increased Contrast for free. The one piece of brand identity is **Pondweed** — a calm
teal-green accent used sparingly.

- **Accent — Pondweed (`accent`):** The sole driver of interaction: the prominent
  action on a screen, the selected tab, links. Per HIG, apply accent color *sparingly*
  on Liquid Glass — to **backgrounds** of prominent controls, not to every label.
- **Accent Quiet (`accent-quiet`):** A desaturated tint for resting/unselected fills
  (e.g., the breathing orb at rest), so the bright accent stays meaningful.
- **Labels (`label`, `label-secondary`, `label-tertiary`):** System label colors,
  never custom hex. Don't repurpose them (e.g., never use `separator` as a text color).
- **Backgrounds (`bg`, `bg-surface`, `bg-surface-raised`):** The **grouped** set,
  because the app is List/Form-driven. Primary for the screen, secondary for cards,
  tertiary for nested content.

Every custom color defines **both light and dark** (plus high-contrast variants), even
though the app is light-first — Liquid Glass adapts foreground/background per appearance,
and Apple recommends shipping both regardless. Aim for ≥ 4.5:1 contrast, ≥ 7:1 for small
custom-colored text.

## Typography

Type is the **system font (SF Pro)**, expressed entirely through **Dynamic Type text
styles** so it scales with the user's chosen size — never hard-coded points. The voice
uses **SF Pro Rounded** (`design: rounded`) for titles and numerals to match the soft,
rounded UI shapes; body copy stays in the default SF Pro for legibility.

- **Display / Title:** Large Title and Title 2 in Rounded, bold/semibold, for the one
  focal element per screen.
- **Body / Secondary:** Body (17pt) for reading; Subheadline (15pt) for supporting text.
- **Timer:** The breath countdown uses a Rounded style with **monospaced digits** so the
  numerals don't shift width as they tick.

Default sizes (Large content size) follow HIG › Typography › Specifications. Layout must
stay legible from xSmall up to the AX5 accessibility sizes — prefer stacked layouts over
inline timestamps at large sizes, and keep the focal element near the top regardless of
text size.

## Layout

Single-column, vertically scrolling, anchored to the **safe area** and the standard
**layout margins** (≈20pt leading/trailing). Long-form reading (session descriptions)
is constrained to the **readable content width** so lines never get uncomfortably wide.

- **Rhythm:** 8pt grid; cards group related controls with 16pt internal padding and
  24pt between sections.
- **Adaptivity:** Respond to size classes and Dynamic Type rather than fixed
  breakpoints. Let the system own bar and sheet insets.

## Materials & Depth

Depth comes from **layering and material**, not shadows.

- **Functional layer (Liquid Glass):** Nav bar, tab bar, toolbars, and sheets are
  system components and adopt **regular** Liquid Glass automatically. Don't give them
  custom backgrounds — it interferes with the system's glass and scroll-edge effects.
- **Content layer (standard materials):** Cards use the **thin** standard material for
  subtle separation within content. Glass never goes in the content layer.
- **Over media:** The breathing-video screen floats a **clear** Liquid Glass control;
  because the video can be bright, add a **35% dim layer** behind it for legibility.
- **Accessibility:** Reduce Transparency and Increase Contrast adapt system components
  automatically. Any custom glass must be tested under both and fall back to an opaque
  fill.

## Shapes

Corners are **continuous** (squircle), not circular, to feel organic and on-platform.

- **Cards:** `radius.lg` (26pt continuous).
- **Inputs / small tiles:** `radius.sm`–`md`.
- **Pills / the Begin button:** `capsule`.
- **Concentricity:** when nesting, inner radius = outer radius − padding, so curves stay
  parallel.

## Components

### Buttons

One **prominent** action per screen at most (HIG: keep prominent buttons to one or two
per view). The primary action uses `borderedProminent` tinted Pondweed; secondary
actions use `bordered`; tertiary/destructive-adjacent use `plain`. The floating
"Begin session" control over media uses `glassProminent`. There is no hover — design
the **highlighted**, **disabled**, and **selected** states instead. Every tappable
control is ≥ **44×44pt**.

### Navigation & Tab Bars

A `NavigationStack` with a **large title** that collapses to inline on scroll, over
regular Liquid Glass. The tab bar tints its selected item with the accent. Don't draw
custom chrome on either — let the system render the glass.

### Lists & Cards

Inset-grouped lists on the grouped background; rows on `bg-surface`; system separators.
Cards are thin-material containers with continuous `radius.lg` corners.

### Symbols

SF Symbols throughout, **hierarchical** by default so a single accent tint reads with
depth. Match symbol **weight** to adjacent text weight and size by **scale**, so icons
track Dynamic Type. Reserve **palette** (accent + accent-quiet) for the few hero icons;
avoid multicolor unless the color carries meaning.

### Motion & Haptics

Spring-driven, slow, restful. The breathing orb pulses on the `emphasized` spring;
transitions use `default`. Light, distinct **haptics** mark inhale peak, exhale end, and
session completion — never decorative buzzing. When **Reduce Motion** is on, drop the
pulse to a static state and cross-fade instead of animating position.

## Do's and Don'ts

- **Do** use the accent on a single prominent control per screen; **don't** tint every
  toolbar button (HIG: color on glass, sparingly).
- **Do** use system semantic colors for labels, separators, and backgrounds; **don't**
  hard-code hex for structural color or repurpose a semantic color's meaning.
- **Do** drive all text from Dynamic Type styles; **don't** ship fixed point sizes that
  ignore the user's text-size setting.
- **Do** let system bars/sheets render their own Liquid Glass; **don't** add custom
  backgrounds that fight the material or the scroll-edge effect.
- **Do** keep glass in the functional layer; **don't** put Liquid Glass in the content
  layer (use standard materials there).
- **Do** provide both light and dark (and high-contrast) variants for every custom color.
- **Do** test with Reduce Motion, Reduce Transparency, Increase Contrast, and AX5 text.
- **Don't** use hover states or mouse-era interactions; design highlighted/selected/
  disabled, and keep every target ≥ 44×44pt.
- **Don't** mix circular and continuous corners in the same view.
