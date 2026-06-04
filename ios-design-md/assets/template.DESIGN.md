---
version: alpha
platform: ios
minimumOS: "26.0"
name: REPLACE_ME
description: One line — what the app is and its personality.
appearance: [light, dark]
tintColor: "{colors.accent}"

# COLORS — prefer system semantic colors for structure; custom colors for identity.
# Custom color = { light: "#…", dark: "#…", lightHC?: …, darkHC?: …, colorSpace?: display-p3|srgb }
# System color = { system: <semantic name> }  (skipped on export; resolved by the OS)
# IMPORTANT: every "key:" needs a space after the colon, or YAML silently drops the token.
colors:
  accent:
    light: "#000000"        # your brand accent — used sparingly, for the prominent action
    dark:  "#FFFFFF"
  label:            { system: label }
  label-secondary:  { system: secondaryLabel }
  separator:        { system: separator }
  bg:               { system: systemGroupedBackground }    # or systemBackground if not List-driven
  bg-surface:       { system: secondarySystemGroupedBackground }

# TYPOGRAPHY — Dynamic Type textStyle + optional weight/design/features. Never fixed sizes.
# textStyle: largeTitle|title|title2|title3|headline|body|callout|subheadline|footnote|caption|caption2
# design: default|rounded|serif|monospaced   features: [monospacedDigit]
typography:
  display: { textStyle: largeTitle, weight: bold }
  title:   { textStyle: title2, weight: semibold }
  heading: { textStyle: headline }
  body:    { textStyle: body }
  caption: { textStyle: caption }

# SPACING — points, 8pt rhythm. margin = screen layout margin.
spacing:
  sm: 8pt
  md: 16pt
  lg: 24pt
  margin: 20pt

# RADIUS — continuous (squircle) unless capsule. continuous/circular need a value; capsule must not.
radius:
  sm:      { value: 10pt, style: continuous }
  lg:      { value: 22pt, style: continuous }
  capsule: { style: capsule }

# MATERIALS — glass-* = functional layer (bars/sheets); ultraThin..thick = content layer.
materials:
  bar:  glass-regular
  card: thin

# SYMBOLS — SF Symbols defaults. mode: monochrome|hierarchical|palette|multicolor
symbols:
  defaultMode: hierarchical
  defaultWeight: medium
  defaultScale: medium

# MOTION — prefer springs; include a reduceMotion fallback.
motion:
  default:      { spring: { response: 0.4, dampingFraction: 0.85 } }
  reduceMotion: { type: easeInOut, duration: 0.2 }

# HAPTICS — UIFeedbackGenerator styles: impactLight/Medium/Heavy/Soft/Rigid,
# notificationSuccess/Warning/Error, selection.
haptics:
  selection: selection

# COMPONENTS — style via system primitives (buttonStyle/controlSize/tint), not raw CSS.
# States are highlighted/selected/disabled (no hover). Keep targets >= 44pt.
components:
  button-primary:
    style: borderedProminent      # one prominent action per screen
    tint: "{colors.accent}"
    controlSize: large
    minHitTarget: 44pt
  nav-bar:
    material: "{materials.bar}"
    titleDisplayMode: large
    tint: "{colors.accent}"
---

# REPLACE_ME

## Overview

Describe the brand personality, audience, and the feeling the UI should evoke (playful or
calm, dense or spacious). This guides the agent when no specific token covers a case.

## Colors

Explain the palette: which colors are system semantic (and why), what the accent is and the
single role it plays, and any brand colors. State that custom colors define light + dark.

## Typography

Name the type voice (SF Pro / rounded / serif) and how the styles map to roles. Note that
everything scales with Dynamic Type.

## Layout

Single-column, safe-area-anchored, ~20pt margins, 8pt rhythm. Constrain long text to the
readable width. Respond to size classes and Dynamic Type, not fixed breakpoints.

## Materials & Depth

Depth via layering, not shadows. System bars/sheets adopt Liquid Glass automatically; cards
use standard materials in the content layer.

## Shapes

Continuous corners; capsules for pills; concentric nesting (inner = outer − padding).

## Components

System components styled by buttonStyle/tint/controlSize. Design highlighted/selected/
disabled, not hover. Every target ≥ 44pt.

## Do's and Don'ts

- **Do** use the accent on a single prominent control per screen; **don't** tint every bar button.
- **Do** use system semantic colors for labels, separators, and backgrounds; **don't** hard-code
  hex for structural color or repurpose a semantic color's meaning.
- **Do** drive all text from Dynamic Type styles; **don't** ship fixed point sizes.
- **Do** let system bars/sheets render their own Liquid Glass; **don't** add custom backgrounds
  that fight the material; **don't** put glass in the content layer.
- **Do** provide light + dark (and high-contrast) variants for every custom color.
- **Do** test Reduce Motion, Reduce Transparency, Increase Contrast, and AX5 text.
- **Don't** use hover states; keep every tap target ≥ 44×44pt.
- **Don't** mix circular and continuous corners in the same view.
