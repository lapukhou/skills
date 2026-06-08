# Prototype rules (`prototype.html`)

Non-negotiable rules for the **clickable prototype** output. Same shell and the same device mock as the board (`board-rules.md`); the difference is that the prototype puts **one device** on the canvas and makes its views **tappable**, so a designer/PM can move screen to screen and feel the flow.

## One device, the same mock as the board

Start from `assets/shell.html`. Place a **single** `.frame` → `.device` → `.screen` on the canvas (skip connectors and extra frames). The device mock, the painted status bar (`9:41` + Dynamic Island), the home indicator, the Liquid Glass material, and the Lucide-icon HUD are identical to the board — a prototype screen looks exactly like a board frame, just clickable.

- The canvas/HUD still pan and zoom, so the device stays framed and centered (`fitAll()` runs on load). That's fine — it's how you reuse the one shell.
- Time is always `9:41`; the Dynamic Island is a solid black pill; on a `.screen.light` the status glyphs flip dark.

## Views live inside `.content`, the router swaps them

The screen's views stack inside the single device's `.content`:

```html
<div class="content">
  <div class="view active" id="view-home">   …default screen… </div>
  <div class="view" id="view-arm-step1">      …next screen…    </div>
  <div class="view cover" id="view-sealed">   …fullScreenCover… </div>
</div>
```

- Exactly **one** view has `active` on load (the entry screen).
- The shell's `go('<name>')` router toggles `active`. A normal push **slides in** (220ms ease-out, baked into `.content .view`). A view with the `cover` class appears with **no animation** — that's the iOS `fullScreenCover` convention (alarms, sealed/verified moments).
- The status bar and home indicator are siblings of `.content`, so they stay put while views swap underneath them.

## Wire taps with `data-go`

Tappable affordances carry `data-go="<viewName>"`; the shell's delegated click handler calls `go()`. No framework, no per-element `onclick`.

```html
<button class="cta" data-go="arm-step1">Arm the Oath</button>
```

- Wire only the transitions named in your plan's flow. A back affordance points `data-go` at the previous view.
- Don't fake runtime-only interactions (camera capture, sensors, haptics) — leave the visible affordance so the flow reads, but it's fine if a tap is a no-op or jumps straight to the resulting screen.

## One honest flow, default state each

A prototype shows **one flow tapped through**, not every state side by side (that's the board's job). Pick 3–5 load-bearing views — typically default → primary action → outcome — and render each in its default state. If a second state is one cheap toggle away and clarifies the flow, add it; otherwise note it as omitted in the report.

## Hit targets ≥ 44px

Every tappable element is at least 44×44px — nav icons, toggles, chevron rows, dots. Wrap small visual affordances (a 10px status dot) in a 44px-tall parent so fingers can hit them. Below 44pt, taps miss often enough that the prototype feels broken.

## Single accent, used sparingly

Your plan's visual tone names what the accent is reserved for — obey it. Per screen: roughly one primary number/identifier, one primary CTA, one commitment-relevant indicator in the accent; everything else neutral. The accent styles screen content only — never the board chrome, labels, or HUD.

## Liquid Glass on the nav layer only

Same as the board: glass (`.glass`) goes on the floating navigation/control layer (tab bars, toolbars, sheets, control pills, the primary-action button) — never on content, never nested. Content (lists, cards, the scroll area, background) stays solid. Because the glass bar blurs what's behind it, keep real content under it so it reads as glass, not a flat panel.

## Style restraint

- Solid/flat content; translucency only on the glass nav layer.
- No drop shadows on interior content — only the device mock's outer shadow and the soft separating shadow under the glass nav layer.
- No emoji as decoration — use [Lucide](https://lucide.dev) glyphs, inlined as SVG (24×24 viewBox, stroke 2, round caps/joins; render at 16–24px). No CDN.
- No springy/bounce motion — the push transition is linear/ease-out (220ms); covers have none.

## Visual pitfalls to check in the render

After you render (SKILL step 6), step through the views (toggle `active`, or temporarily call `go('<name>')`) and eyeball each:

- **Centered overlays need a positioning context** — the big number inside a progress ring needs its wrapper `position: relative` and the value layer absolutely centered, or it floats to the top and the arc clips it.
- **Grouped lists are ONE card, not N floating cards** — a single rounded container with hairline row separators (`border-bottom`, none on the last), no per-row radius, no inter-row gap.
- **Sheets/covers fit** — a `.cover` or bottom sheet's content (title, options, CTA) fits above the home indicator, not past the device edge.
- **Status glyphs match the screen** — dark glyphs on `.screen.light`, light on dark.
- **Content fits its frame** — `.content` is `overflow:hidden`; trim rows or tighten spacing so each view composes to fit ≈390×760.
- **The active view is the right one** — exactly one `active` on load; every `data-go` points at a real `view-<name>`.

## File shape

- Single `.html` file. No CDN, no build step, no external images (inline SVG data URLs only).
- Self-contained `<style>` and `<script>` — the shell's pan/zoom + the `go()` router.
- Saved as `prototype.html` in the working directory (or next to the input spec / a path the user names).
- Typical size: 500–1000 lines for 3–5 wired views.
