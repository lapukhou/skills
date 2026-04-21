# Baseline rules

Non-negotiable. These come from an internal "Mobile prototype" system prompt tuned on real-device pin-to-home-screen behaviour. Skip or modify these and the prototype will look amateur on a real iPhone.

## Required `<head>` tags

Without these, the iOS "Add to Home Screen" banner won't fire and the prototype won't install cleanly.

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="<short prototype title>">
<link rel="apple-touch-icon" href="<data URL or icon.png>">
<link rel="icon" href="<same>">
```

For the icon, an inline SVG data URL is fine. Keep the mark simple: a single glyph or monogram on a solid background, no gradients or photos, readable at 60×60. Don't spend a lot of time on it — this is a prototype.

## Layout — full-bleed with desktop device frame

Phone viewport: fill the entire viewport, honour safe-area insets, no page chrome, edge-to-edge content.

Desktop viewport (≥700px): center the app inside a 390×844 rectangle, round the corners (44px), drop it in a soft shadow against a dark backdrop. This is the only interior shadow allowed.

```css
html, body { margin: 0; height: 100%; overscroll-behavior: none; }
body {
  background: #111;              /* the desktop backdrop, outside the frame */
  display: grid;
  place-items: center;
}
#app {
  width: 100vw;
  height: 100vh;
  background: <app-bg>;
  padding-top: env(safe-area-inset-top);
  padding-bottom: env(safe-area-inset-bottom);
}
@media (min-width: 700px) {
  #app {
    width: 390px;
    height: 844px;
    border-radius: 44px;
    overflow: hidden;
    box-shadow: 0 30px 80px rgba(0,0,0,0.35);
  }
}
```

## Wrap app content in `<div id="app">`

Navigation, state, transitions, forms — everything lives inside this one wrapper. The wrapper is what the media query targets.

## No fake chrome

Do not draw a fake iOS status bar (the "9:41 · battery · wifi" strip at the top) or a fake virtual keyboard at the bottom. When pinned to home screen, real iOS chrome composites on top — a painted fake looks doubled and amateur. Leave the space for `env(safe-area-inset-top)` / `env(safe-area-inset-bottom)` to reserve.

Same applies to the desktop device-frame preview. No painted status bar inside the phone rectangle.

## Hit targets ≥ 44px

Every tappable element: at least 44px × 44px. Applies to nav-bar icons, toggles inside pills, dots in timelines, chevron rows, everything. For small visual affordances (e.g., a 10px dot as a status indicator), wrap them in 44px-tall parents so fingers can actually hit them.

This is an iOS Human Interface Guideline — below 44pt, tap targets miss often enough that it feels like the phone is broken.

## Single accent color, used sparingly

The PRD's `Surface > Visual Tone` section names what the accent is reserved for (e.g., "mission target and Verified Wake identity line"). Obey it.

When in doubt, use the accent for:
- One primary number or identifier per screen (e.g., the day count, the streak)
- The primary CTA on that screen
- Progress indicators for commitment-relevant state

Everything else stays in the neutral palette. A prototype that splashes the accent on every card looks generic; one that reserves it looks designed.

## Motion & style restraint

- No gradient backgrounds (solid colors only).
- No drop shadows on interior components. The desktop-frame shadow is the only exception.
- No springy/bounce motion. Linear and ease-out only. Typical push transition: 220ms ease-out.
- No emoji as decoration — use SF-symbol-style inline SVG glyphs (16–24px, 1.5–2px stroke).
- No hand-drawn SVG illustrations. If the design needs art, use a placeholder rectangle and ask the user.

## File shape

- Single `.html` file
- No CDN, no build step
- No external images (inline SVG data URLs only)
- Self-contained `<style>` and `<script>` blocks
- Typical size: 600–1200 lines for 4–5 views
