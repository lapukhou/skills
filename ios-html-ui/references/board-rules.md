# Board rules (`mockups.html`)

Non-negotiable rules for the **board** output. These are what separate "a real design board you'd present in a review" from "a web page with some phone pictures on it." Same shell and the same device mock as the clickable prototype output (`prototype.html`); the difference is that the board lays out **many static frames** on the canvas, while the prototype puts **one clickable device** on it — see `prototype-rules.md`.

## The board, not the device, is the page

The whole viewport is an infinite dark canvas (a Figma/Sketch board). The iPhone screens are static **mockups** placed on it. There is no `#app`, no `env(safe-area-inset-*)`, no full-bleed. Start from `assets/shell.html`, which has the board, pan/zoom, the device mock, and the connector helper baked in.

- `#viewport` is the fixed window; `#canvas` is the transformable plane (pan + zoom).
- Every screen is a `.frame` (absolute `left`/`top` on the board) → `.frame-label` + `.device` → `.screen`.
- The board has a faint dotted grid and a neutral `--board` background, independent of the app palette.
- **Canvas theme:** the board chrome ships **dark** and flips to **light** via the HUD theme button (sun-moon) or the `T` key — this recolors only the background, grid, labels, connectors and HUD, never the device screens (the bezel stays black). To open a board light by default, add class `canvas-light` to `<body>`.

## Paint the status bar — DO draw chrome

This is the **opposite** of the pin-to-home prototype. On a static Figma-style mock, a painted status bar (`9:41`, Dynamic Island, signal/wifi/battery glyphs) and a home-indicator pill are *expected* — they make each screen read as a real iPhone. The shell's `.statusbar`, `.island`, and `.home-indicator` provide them.

- Time is always `9:41` (Apple's convention).
- The Dynamic Island is always a solid black pill, on both dark and light screens.
- On a light/bright screen, add class `light` to `.screen` so the status glyphs flip to dark.
- **Exception — screenshot boards (video input):** when the frame is a captured screenshot (`.screen > img.shot`, see SKILL.md "Video input → screenshot board"), the recording *already* contains its own status bar, so do **not** paint one — just drop the image in.

## Static screens — no app interactivity

The screens do not respond to taps. No in-screen routing, no tap handlers, no form state, no step transitions. The ONLY interactivity in the whole file is **canvas navigation** — that's navigating the board, not operating the app. If you find yourself wiring `data-go` / the `go()` router to change screen content, you're building the **prototype** output, not the board — see `prototype-rules.md`.

The shell provides two canvas tools (Figma convention): the **Hand tool** (default — drag to pan, and `user-select` is off so dragging across a mockup never highlights its text) and the **Select tool** (re-enables native text selection so a reviewer can copy a label; drag-panning is disabled). Shortcuts: `H` / `V`, and hold `Space` for a temporary Hand. Keep this behaviour — accidental text selection while panning is the single most common feel-bug on a board like this.

Each `.screen` content is designed to fit its frame (≈390×760 below the status bar) with `overflow: hidden` — compose it to fit, don't rely on scroll.

## States are first-class — this is the point

A static board's superpower over a clickable prototype: you can show **every meaningful state of a view at once, side by side**. When your screen plan lists states for a view (default, empty, error, success, permission-missing, loading…), render each as its **own frame** reusing the same screen markup, labelled with the state. Don't collapse them into one "default" frame the way the prototype skill often must.

## Labels are required

Every frame carries a `.frame-label`: the view name and the state (`Bedtime Launcher · default`). A board of unlabelled phones is unreadable in a review. Use the view names from your screen plan; add a short id (`V1`, `V2`) if you have one.

## Every frame gets a stable screen ID

This is what makes the board *addressable* — so the user can point at one mockup and say "improve `9f2ac3b1`" and you can jump straight to that frame. Two rules, kept in lockstep:

- The frame's DOM id is `screen-<uid>` (e.g. `id="screen-9f2ac3b1"`).
- A `.frame-uid` handle shows the same `<uid>` (rendered as `#9f2ac3b1`, **borderless**) next to a **copy button** (Lucide `copy` icon). Clicking it puts **`Screen ID: <uid>`** on the clipboard and animates the icon to a **green Lucide `check`** for confirmation. The handle is a **direct child of `.frame`, placed after `.device`**, so it sits **centered beneath the device** — separate from the `.frame-label` (id + name + state), which stays above the device. Markup: `.frame-uid > .uid-text + button.uid-copy`.

Make `<uid>` a **random, UUID-style hex handle** — 8 lowercase hex characters, like a truncated UUID (`9f2ac3b1`, `4e1afa07`, `b73c0d12`). It carries no meaning on purpose: a frame's human-readable identity lives in its `.frame-label` (name + state), so the badge stays a stable, opaque handle even when you rename the view or change its state. Generate the hex arbitrarily (any 8 chars from `0-9a-f`); just keep it **unique across the whole file** and **stable for the life of the board** — once assigned, never change it, or the user's saved references break. Because `connect()` (and any later edit) refers to the same `screen-<uid>` string, generate each id **once** and reuse that exact string verbatim — there is one canonical id per frame, no parallel naming scheme. When the user asks to edit a screen by id, grep the file for `screen-<uid>` and edit only that frame block.

## Layout: read like a flow

Arrange frames left-to-right / top-to-bottom in the order a user moves through them (your plan's core flow), not in a dense uniform grid. Group screens of one flow on a row; start a new flow on a new row. Generous gutters (≈140px horizontal between frames, ≈220px between flow rows) so labels and connectors breathe. Add `.section-label` headers above each flow group when there's more than one flow — place them ~150px **above** the row's frames and keep the sub to one short line, or the wrapping sub collides with the frame labels beneath it (the shell caps `.section-label` width to make the wrap predictable).

## Flow connectors

Use the shell's `connect(fromId, toId, label)` to draw an arrow between frames along your plan's core flow. Connectors render behind the frames so they never cover content.

**Which arrows.** Only connect transitions that *exist* in the flow, and keep it sparse — a few load-bearing arrows beat a spaghetti graph. `connect()` draws right-edge → left-edge, so wire left-to-right neighbours within a flow row and let reading order + the section header carry the jump between rows, rather than a backward-curving arrow.

**Which labels — and how to write them.** A label names the *trigger*: how the user gets from A to B. Three rules keep labels load-bearing instead of noisy:

- **Label the exception, not the rule.** Almost every step in a linear flow advances by tapping the screen's one primary button — so a label that just says `tap` / `next` is noise repeated on every arrow. Leave those **blank**. Only label a trigger that *differs* from the default CTA tap: a **drag/swipe**, a **tab-bar switch**, a **system dialog**, a **long-press / gesture**.
- **Disambiguate branches.** When one screen has more than one outgoing arrow, label each so it's clear which action leads where (e.g. `tap Arm` vs `oath sealed`). With a single linear next-step there's nothing to disambiguate — leave it blank.
- **Name the object, not just the verb.** `drag tier`, `Allow access`, `Analytics tab` — not a bare `drag` / `allow` / `tab`, which leaves "what?" unanswered. The object is what makes the label informative. And a **continuous gesture spread across several state-frames** (e.g. one slider drag stepping through tier states) is labelled **once** on its first edge, not repeated on every step.

Net effect: most arrows carry no label; the few that do read as `<verb> <object>` and flag the genuinely non-obvious moves.

## Single accent color, used sparingly

Same restraint as the prototype output. Your plan's visual tone names what the accent is reserved for — obey it. Per screen: roughly one primary number/identifier, one primary CTA, one commitment-relevant indicator in the accent; everything else neutral. A board where every screen splashes the accent looks generic; reserved accent looks designed. The accent styles screen content only — never the board chrome, labels, or connectors.

## Liquid Glass is the default material — on the nav layer only

These screens default to Apple's **Liquid Glass** look, but grounded the way Apple's docs prescribe — glass on the *floating navigation/control layer*, never on content. The rules below are taken from Apple's official documentation; obey them exactly, because "glass everywhere" is the canonical misuse.

- **Reserve glass for the navigation layer that floats above content** — tab bars, toolbars/nav bars, sheets, search/control pills, the FAB-style primary action. These get the `.glass` material from the shell (translucent tint + `backdrop-filter` blur + hairline stroke + a soft separating shadow).
- **Never put glass on content.** Lists, cards, table rows, the main scroll area, charts, the screen background stay **solid/flat** in the content layer. A glass tableview "competes with other elements and muddies the hierarchy" — keep content opaque. ([Adopting Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass))
- **No glass on glass.** Don't stack two glass layers; the system collapses nested glass to a vibrant fill. Elements sitting *on* a glass bar (a label, a selected segment) use fills / transparency / vibrancy, not a second `.glass`. ([Adopting Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass))
- **Limit it to the few most important controls** — the top-level interactive layer the user touches. If most of the screen is glassy, you've overused it. ([Meet Liquid Glass · WWDC25](https://developer.apple.com/videos/play/wwdc2025/219/))
- **Legibility first.** The glass layer needs clear separation from the content scrolling behind it; rely on the blur + hairline stroke + soft shadow the `.glass` class provides, and keep on-glass text/glyphs high-contrast.

Because the floating glass bar blurs whatever scrolls behind it, compose each screen so there's real content *under* the bar in the render — that's what makes the material read as glass rather than a flat panel.

## Style restraint (screen content)

- Content layer is solid/flat — no gradient backgrounds, no translucency. Translucency belongs only to the Liquid Glass nav layer (see above).
- No drop shadows on interior content components. The only shadows allowed are the device mock's outer shadow and the **soft separating shadow under the floating glass nav layer**.
- No emoji as decoration — use [Lucide](https://lucide.dev) glyphs, inlined as SVG (24×24 viewBox, stroke 2, round caps/joins; render at 16–24px). Copy the path data from lucide.dev; no CDN.
- No hand-drawn SVG illustrations. If art is needed, use a placeholder rectangle and ask.
- CTAs and toggles are drawn in their resting/representative state (e.g. a toggle that's "on" if that's the state being shown). They don't animate.

## Visual pitfalls to check in the render

Valid markup routinely renders wrong. After you render the board (SKILL step 6), eyeball every screen for these — they're the defects that recur and that only a render reveals:

- **Centered overlays must have a positioning context.** Text centered over a progress ring/donut (the big number inside it) needs its wrapper set `position: relative` and the value layer absolutely centered (`top/left/right/bottom` or `top:50%;transform`) over the SVG. Forget the `relative` on the wrapper and the value floats to the top of the screen and the arc clips it.
- **Grouped lists are ONE card, not N floating cards.** iOS inset-grouped lists are a single rounded container with hairline separators between rows — not each row as its own bordered, gapped pill. Wrap the rows in one element with the border + radius + `overflow:hidden`; give rows a `border-bottom` (none on the last), no per-row radius, no inter-row gap.
- **Modal sheets sit at the bottom and fit.** A `.sheet` is pinned to the bottom over a dimmed parent, with a grabber; its content (title, options, CTA) must fit above the home indicator — not overflow past the device edge.
- **No emoji slipped in.** Re-read the "no emoji as decoration" rule against the actual render — a celebratory 🎉 or ✅ is easy to leave in a success state; replace with an inline SVG glyph or plain text.
- **Status glyphs match the screen.** On a `.screen.light`, the signal/wifi/battery glyphs and time must be dark (the shell flips them via `.screen.light .statusbar`); on a dark screen they're light. A light screen with light glyphs is invisible.
- **Content fits its frame.** `.content` is `overflow:hidden` (static mock, no scroll) — if a list or chart is taller than ~760px it gets silently cut. Trim rows or tighten spacing so each screen composes to fit.

## File shape

- Single `.html` file. No CDN, no build step, no external images (inline SVG data URLs only).
- Self-contained `<style>` and `<script>`. The only script is the board's pan/zoom/connect helpers.
- Saved as `mockups.html` in the working directory (or a path the user names).
- Typical size: 700–1500 lines for 6–12 screen frames (more frames than the prototype, because states multiply).
