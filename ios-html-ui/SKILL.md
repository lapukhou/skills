---
name: ios-html-ui
description: Turns ANY iOS app input — a one-line idea, a paragraph, a concept, a UX.md / PRD, even a screenshot — into self-contained HTML iPhone screens, in one of two shapes the skill asks you to choose: a static design board (mockups.html — many screens and their states laid out on a pannable, zoomable Figma/Sketch canvas) or a clickable prototype (prototype.html — one device you tap through, screen to screen). Both render from the same shell: a 390×844 device mock with a painted status bar + Dynamic Island, Liquid Glass on the nav/control layer, Lucide icons, and a restrained iOS-idiomatic look. Use whenever the user wants to SEE an iOS app's screens, mock up an idea, sketch a flow, build a clickable prototype, visualize a spec, or turn a UX.md/PRD into tappable screens — e.g. "mock up the screens for this idea", "make a Figma-style board of these views", "build a clickable prototype of this spec", "I want to tap through this before we build", "show me what this app would look like", "у меня есть идея — покажи экраны", "сделай кликабельный прототип", "набросай макеты на канвасе". A **screen-recording / video** (`.mp4`/`.mov`/`.webm`) of an app is a special input: this skill ALWAYS turns it into a static board of the REAL screens (extracted from the video, never a prototype, never hand-coded) — trigger on "make a board / mockups from this screen recording", "turn this app video into a Figma board of screens", "разложи экраны из видео-записи на канвас", "собери доску из записи онбординга". Prefer frontend-design only for non-iOS web UI.
---

# iOS HTML UI (board + clickable prototype)

Generate self-contained HTML iPhone screens from whatever the user gives you. Two output shapes, one shell:

- **`mockups.html`** — a **static design board**: the load-bearing views *and their meaningful states* laid out side by side on a pannable, zoomable Figma/Sketch-style canvas. Best for surveying the whole app and comparing states. Screens are inert (canvas pans/zooms; the screens don't respond to taps).
- **`prototype.html`** — a **clickable prototype**: one device, centered, that you **tap through** screen to screen (push + fullScreenCover transitions). Best for *feeling* a single flow before build.

Both render from `assets/shell.html`: the same 390×844 device mock, painted status bar + Dynamic Island + home indicator, Liquid Glass material on the nav/control layer, [Lucide](https://lucide.dev) icons, and the same restrained iOS-idiomatic look. The board lays out many frames; the prototype puts one device on that same canvas and makes its views clickable.

## Input — anything

There is no required input format. Accept whatever the user has:

- A **one-liner or paragraph idea** → derive a lightweight screen plan yourself (see `references/screen-plan.md`).
- A **concept brief / `CONCEPT.md`** → pull the mechanics, screens, and tone from it.
- A **`UX.md` / PRD** (Garrett's UX-planes, e.g. from `concept-to-ux-spec`) → read it and build from its View Inventory, Flows, and Surface; don't reinvent structure (see `references/spec-extraction.md`).
- A **screenshot or brand reference** → match its tone and structure.
- A **video / screen-recording** of an app (`.mp4`/`.mov`/`.webm`) → a **special case with its own path**. It always becomes a **board of the real screens** (never a prototype, never hand-coded UI): extract the screens with the **`video-screen-extractor`** skill and embed the actual frames. Jump straight to **"Video input → screenshot board"** below and skip the design-from-scratch steps.

If the input is too thin to design from, ask 2–3 tight clarifying questions (who's it for, the single core action, the mood) — don't interrogate. If it's a full spec, read it end to end before drawing. Default platform is iPhone.

## Workflow

### 1. Understand the input

Pin down the three things that drive every screen: the **one core job**, the **primary user**, and the **emotional/visual tone**. If a full spec was given, this comes straight from it; if a thin idea, derive or ask. Note the platform (default iPhone).

### 2. Ask which output to build

**If the input is a video, don't ask — it is ALWAYS a board (`mockups.html`); jump to "Video input → screenshot board" below.** Otherwise, unless the user already said, ask: **a static board (`mockups.html`), a clickable prototype (`prototype.html`), or both?** One line, then proceed. Rule of thumb to offer them: a board is better for *seeing every view and state at once*; a prototype is better for *tapping through one flow*. If they say "just make it" with no preference, default to the **board** (it shows more, faster) and say so.

### 3. Derive a lightweight screen plan

See `references/screen-plan.md`. Produce (briefly):

- **Core job + primary user + MVP thesis** (one line each)
- **Visual tone**: time-of-day → dark or bright screens, a single accent color and what it's reserved for, flat textures (no gradients)
- **Navigation structure**: tab bar vs. single stack vs. a creation flow — the iOS-idiomatic pattern for this app
- **4–8 views**, each with its components (top→bottom) and meaningful **states** (default, empty, error, success…)
- **The core flow(s)**: the order a user moves through the views

Choose iOS-idiomatic controls (segmented control vs. menu, list vs. grid, CTA & search placement, push vs. present, large-title vs. inline title, 44pt tap targets, safe-area-aware layout). Keep sample data real-sounding and consistent across screens.

If you're building **both** outputs, plan once and render twice.

### 4. Confirm scope

Show the derived view list and ask which views/states to include and how broad to go. Default if they say "just make it":

- **Board**: the load-bearing views, **each expanded into its meaningful states** — the board exists to show states side by side.
- **Prototype**: 3–5 load-bearing views wired into one honest flow (default → primary action → outcome), default state each.

Omit states only meaningful at runtime (a live camera capture, an alarm firing) unless asked.

### 5. Build from the single shell

Read `references/board-rules.md` (board) or `references/prototype-rules.md` (prototype) before writing HTML, then start from `assets/shell.html`. It bakes in the canvas, pan/zoom, the device mock, the painted status bar, the Liquid Glass material, the Lucide-icon HUD, and the `go()` view router.

**Shared rendering (both modes):**
- One device per screen: `.device > .screen > [.statusbar, .content, .home-indicator]`. Content is **solid**; Liquid Glass (`.glass`) goes only on the floating nav/control layer (tab bars, toolbars, sheets, control pills) — never on content, never nested.
- **All glyphs are [Lucide](https://lucide.dev) icons**, inlined as SVG (24×24 viewBox, stroke 2, round caps/joins) — copy the path data from lucide.dev; no CDN, keep the file self-contained.
- Restraint: flat fills, no gradients, no interior shadows, accent reserved for one number / one CTA / one progress signal per screen.

**Board (`mockups.html`):** for each view + state, copy a `.frame` block, set `left/top`, fill `.content`, give it a stable `screen-<uid>` id (a random UUID-style hex handle, e.g. `screen-9f2ac3b1` — see board-rules) and label. Lay frames in flow order (left→right within a flow, new flow on a new row), letting reading order and section headers carry the flow.

**Prototype (`prototype.html`):** place ONE `.device` on the canvas (skip the extra frames), stack the views inside its `.content` as `<div class="view" id="view-<name>">` with exactly one `active`; add `data-go="<name>"` to tappable affordances (the `go()` router swaps views — push slides in, a `.cover` view appears with no animation, per iOS fullScreenCover).

Save the file(s) in the working directory (or next to the input spec) unless the user names a path.

### 6. MANDATORY — render and fix what you see

Writing valid HTML is not the same as a good result. **Before reporting, render and look at the actual pixels** — a clipped ring, lists that float like cards, text overlapping an arc, a sheet off-screen. Render with headless Chrome (works even when browser MCP tools are disconnected):

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1600,1000 --screenshot=/tmp/ui.png "file:///ABS/PATH/<file>.html"
```

The board auto-`fitAll()`s on load. To inspect one screen, crop with `sips --cropToHeightWidth H W --cropOffset Y X /tmp/ui.png --out /tmp/crop.png` and Read the PNG. For the prototype, screenshot each key view (toggle the `active` view, or temporarily call `go('<name>')`). **Then iterate**: fix each visual defect, re-render, look again. Delete scratch PNGs when done. Don't report until you've eyeballed a render and the pitfalls in the rules file are clean.

### 7. Report

Summarize for the user (under 15 bullets):

- The input as you understood it (core job, primary user, tone) — so they can correct a misread
- Which output(s) you built and where the file(s) are
- Which views/states were rendered; which you omitted and why
- For the board: that each frame has a **screen ID** badge — a random hex handle like `#9f2ac3b1`, centered under the device, click to copy — so they can ask you to refine one screen by id (e.g. "tighten up `9f2ac3b1`")
- For the board: that the **canvas has a dark/light theme toggle** (the sun-moon button in the HUD, or the `T` key)
- Any assumptions you made to fill gaps; anything trivial to add in a second pass

## Video input → screenshot board

When the input is a screen-recording, the screens already exist — your job is to capture them faithfully and lay them out, **not to redesign them**. The output is always a board; never a prototype, never hand-coded UI. This replaces steps 2–5 above; steps 6 (render) and 7 (report) still apply.

1. **Require the extractor — this is a hard dependency.** This path depends on the **`video-screen-extractor`** skill. Check that it is available before doing anything else. **If it is not available, STOP** — do not fall back to a manual `ffmpeg` dump or to hand-coding screens (naive extraction yields blurry transition frames and silently misses screens, which is exactly what that skill exists to prevent). Tell the user the board needs the `video-screen-extractor` skill and ask them to enable/connect it, then wait. Only continue once it's available.

2. **Extract the screens.** Run `video-screen-extractor` on the video. It samples for *settled* frames (dropping transitions, loaders, half-faded buttons) and dedups, producing `<name>_screens/` with one clean PNG per screen, a `manifest.csv`, and a `contactsheet.png`.

3. **Curate — include every distinct screen.** Read the contact sheet. A recording's screens often *look* alike but are different (e.g. "Build automation ONE" vs "TWO", a privacy explainer vs a permission prompt) — judge by **headline / purpose, not gestalt**, and **default to keep**. Drop only a frame that is the *identical screen in the identical state* (a pose/step recapture), and say why. Prove completeness with the extractor's `coverage_check.py`: every `manifest.csv` row must be consciously kept or dropped — open the long-duration unaccounted ones before dropping (a mislabel can hide a real miss).

4. **Build the board from the real frames — don't re-code screens.** Each `.frame`'s `.screen` is just the screenshot: `<div class="screen"><img class="shot" src="<frame>"></div>` (the shell ships a `.shot` rule). The recording already carries its own status bar, Dynamic Island and home indicator, so **don't paint a status bar** and don't add `.content` / `.glass` / Lucide icons — those are for *designed* screens, not captured ones. Embed each frame as a **downscaled base64 JPEG** (≈780px wide, quality ~4) so the file stays self-contained. Otherwise it's a normal board (see `references/board-rules.md`): random hex `screen-<uid>`, a `.frame-label` (name + state you read off the screen) above and the centered `#uid` badge below, frames in flow order.

5. **Keep a builder.** Writing a small script that does step 4 end-to-end (downscale → base64 → emit frames with hex uids from a curated list) is worth saving next to the output, so the board can be regenerated when frames or curation change.

Then **render and fix** (step 6) and **report** (step 7) — including which screens you dropped and why.

## Reference material

Read these only when you need them — they aren't free to pull into context.

- `references/screen-plan.md` — how to go from any input to a designable screen plan (core job, tone, views, states, flows). Read in step 3. ~50 lines.
- `references/spec-extraction.md` — when the input is a `UX.md` / PRD: a section→decision cheat sheet. Read when a spec is given. ~80 lines.
- `references/board-rules.md` — board mode: board structure, painted status bar, states-as-frames, labels, flow layout, restraint, render pitfalls. Read before building a board. ~90 lines.
- `references/prototype-rules.md` — prototype mode: the view router, push/cover transitions, 44pt hit targets, one honest flow. Read before building a prototype. ~80 lines.
- `references/example-board.html` — a real board built with this shell: a few screens with multiple states. Open only for a concrete pattern (frame placement, device mock); the prototype reuses the same screen rendering, so it's the reference for both modes' look. ~350 lines.
- `references/example-spec.md` — a sample `UX.md` / PRD input (Garrett planes). Read alongside `spec-extraction.md` to see how a spec phrase maps to a UI choice.
- `assets/shell.html` — the single shell both outputs start from: canvas + pan/zoom, device mock, painted status bar, Liquid Glass, Lucide-icon HUD, the `.shot` rule for screenshot frames, and the `go()` view router. Start here.
- **`video-screen-extractor` skill** (separate skill, hard dependency for the video path) — extracts the settled screens from a recording (`extract_screens.py`) and proves curation completeness (`coverage_check.py`). The "Video input → screenshot board" path cannot run without it; if it's missing, stop and ask the user to enable it.

## What to avoid

- **Building both shapes when one was asked for.** Confirm the output in step 2; don't silently produce both.
- **Glyphs that aren't Lucide**, or hot-linking a Lucide CDN. Inline the Lucide SVG path data; keep the file self-contained.
- **Liquid Glass on content, or glass-on-glass.** Glass is for the floating nav/control layer only; content stays solid, never nest `.glass` in `.glass`. "Glass everywhere" is the canonical misuse.
- **Making board screens clickable**, or leaving prototype screens inert. The board's interactivity is canvas pan/zoom/fit; the prototype's is `data-go` taps.
- **Collapsing states** (board) — its whole value is default / empty / error / success side by side.
- **Emoji / gradients / left-border accent stripes / accent on every surface** — AI-design tells; keep the restraint.
- **Nesting HTML comments.** HTML comments don't nest: the first `-->` closes the outer `<!--`, so a `<!-- … -->` inside another comment block leaks the rest into the DOM (stray markup, an unbalanced `</div>`, literal `=== -->` text) and breaks the layout. Never put `<!--`/`-->` inside another comment; use plain text or brackets `[ … ]` for inline notes instead.
- **Inventing scope the input doesn't imply** — don't bolt on onboarding, settings, social, or monetization screens unless asked.
- **Reading the example HTML by default** — they're large. Open only for a specific question the shell doesn't answer.
- **For video input: asking board-vs-prototype (it's always a board), re-coding screens by hand instead of embedding the extracted frames, painting a status bar over a screenshot, or improvising an `ffmpeg` extraction when `video-screen-extractor` is unavailable — stop and ask for it instead.**
