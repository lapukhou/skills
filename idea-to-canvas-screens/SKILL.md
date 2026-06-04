---
name: idea-to-canvas-screens
description: Turns a free-form iOS app IDEA (a sentence, a paragraph, a napkin pitch — no PRD or spec required) into a single self-contained HTML file that lays out static iPhone screen mockups on a pannable, zoomable design canvas — like a Figma/Sketch board — saved as screens.html. A mandatory step runs the derived screen plan through the apple-hig-expert skill to ground every layout, component, and navigation choice in Apple's Human Interface Guidelines BEFORE any mockup is drawn. Use this whenever the user has an app idea (not a finished spec) and wants to SEE screens: "I have an app idea, mock up the screens", "sketch the main screens for this idea", "give me a Figma-style board for this concept", "what would the screens look like", "static mockups of this app idea", "design the key screens and their states", "у меня есть идея приложения, покажи экраны", "сделай макеты экранов по этой идее", "набросай экраны на канвасе", "покажи как это могло бы выглядеть" — even when they don't say "canvas" or "HTML". Each screen is a static 390×844 iPhone mock WITH a painted status bar and Dynamic Island, labelled with its view name/state, arranged in flow order with connector arrows; the canvas pans and zooms but the screens themselves do not respond to taps. Prefer this over prd-to-html-prototype when the input is a loose idea rather than a Garrett-planes PRD, and when the user wants a board/overview rather than a single clickable flow. Prefer frontend-design only for non-iOS web UI. The fast path from raw idea → HIG-grounded screen board, no spec-writing in between.
---

# Idea → Canvas Screens

Generate a single self-contained HTML file that lays out **static** iPhone screen mockups on a pannable, zoomable **design canvas** — a Figma/Sketch-style board — starting from nothing more than a **free-form app idea**. Every layout, component, and navigation choice is grounded in Apple's Human Interface Guidelines via a **mandatory** pass through the `apple-hig-expert` skill before any mockup is drawn.

## When this skill fits

The user has an idea — a sentence, a paragraph, a pitch — and wants to *see* what the app's screens could look like, fast, without first writing a PRD. They are not asking for a clickable prototype to tap through, and not for a generic web UI. They want an iOS-idiomatic board of static screens, with the key states shown side by side.

This is the loose-input sibling of `prd-to-html-prototype` (which needs a full Garrett-planes PRD and produces one clickable flow). The two differ:

| | `prd-to-html-prototype` | `idea-to-canvas-screens` (this) |
|---|---|---|
| Input | a full PRD | a free-form idea |
| HIG step | — | **mandatory** apple-hig-expert pass before drawing |
| Artifact | one clickable flow | a board of static mockups |
| Interaction | tap through the app | pan/zoom the canvas; screens are inert |
| Status bar | none (pin-to-home) | **painted** (9:41 + Dynamic Island) |
| States | usually one per view | **every meaningful state, side by side** |
| Output file | `prototype.html` | `screens.html` |

If the user already has a PRD, you can still use this skill, but prefer reading the PRD instead of inventing structure. If they want a single tap-through flow, use `prd-to-html-prototype`. For non-iOS web UI, use `frontend-design`.

## Output contract

One file: `screens.html`. Self-contained — no CDN, no build step, no external images; all icons inline SVG. The page is a dark canvas board; iPhone mockups sit on it as labelled static frames; a small HUD offers zoom/fit. Pan with trackpad/drag, zoom with ⌘-scroll or the HUD, "fit all" frames the whole board. Save it in the working directory unless the user names a path.

## Workflow

### 1. Understand the idea; ask only what blocks the design

Read the idea and pin down the three things that drive every screen decision: the **one core job** the app does, the **primary user**, and the **emotional/visual tone**. If the idea is too thin to design from, ask 2–3 tight clarifying questions (who is it for, what is the single most important action, what's the mood) — but don't interrogate. A one-paragraph idea is usually enough to proceed. Default platform is iPhone.

### 2. Derive a lightweight screen plan

You have no PRD, so you author a minimal plan yourself — just enough to design from. See `references/idea-to-screens.md` for how. Produce, in your head or briefly on screen:

- **Core job + primary user + MVP thesis** (one line each)
- **Visual tone**: time-of-day orientation (→ dark or bright screens), a single accent color and what it's reserved for, texture rules (flat, no gradients)
- **Navigation structure**: tab bar vs. single stack vs. a creation flow
- **4–8 candidate views**, each with its components (top-to-bottom) and its meaningful **states** (default, empty, error, success, …)
- **The core flow(s)**: the order a user moves through the views

Keep sample data real-sounding and consistent across screens (same name, same numbers).

### 3. MANDATORY — run the plan through apple-hig-expert

This step is **not optional**. Before drawing anything, invoke the `apple-hig-expert` skill (via the Skill tool) and have it review the derived plan against Apple's Human Interface Guidelines. Ask it specifically about:

- **Navigation pattern**: is a tab bar / navigation stack / sheet / full-screen cover the right choice for this app's structure? When to push vs. present.
- **Component choices**: for each key view, the iOS-idiomatic control (e.g. segmented control vs. menu, list vs. grid, the right CTA placement, search placement).
- **Layout & metrics**: safe areas, tap-target sizing, large-title vs. inline nav titles, spacing conventions, where the Dynamic Island and home indicator sit.
- **Presentation & states**: which surfaces should be modal, how empty/error/loading states should read, destructive-action treatment.
- **Liquid Glass**: these screens default to Apple's Liquid Glass look. Confirm *where* glass belongs — the floating navigation/control layer (tab bars, toolbars, sheets, control pills) — and that content (lists, cards, the scroll area, background) stays solid. Glass-on-content and glass-on-glass are the canonical misuses; have apple-hig-expert verify the plan avoids them, citing [Adopting Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass) and [HIG · Materials](https://developer.apple.com/design/human-interface-guidelines/materials).

Take its guidance — **with live citations to Apple's HIG** — and **revise the plan** accordingly. Record the load-bearing HIG decisions so you can report them.

**This step requires grounding in Apple's LIVE documentation, not memory.** `apple-hig-expert` cites the HIG via the xcode MCP (`DocumentationSearch`). It is a **hard stop** if that grounding can't happen — meaning any of:

- the `apple-hig-expert` skill isn't available in the environment, or
- it runs but **cannot reach Apple's live docs** (the xcode MCP isn't connected, and Apple's HIG pages don't render via WebFetch — they're JS-heavy SPAs that return no usable text).

In any of those cases, **do not build the board on convention/memory**. Stop and tell the user the mandatory HIG step can't be grounded in this environment, and what would unblock it (connect the xcode MCP so `apple-hig-expert` can query the live HIG). Convention-based "HIG-flavored" guesses are exactly what this step exists to prevent — uncited HIG is not acceptable here. Do not proceed to step 4 until a live-grounded, cited HIG pass is complete.

### 4. Confirm scope with the user

Show the (HIG-revised) view list and ask which views to include and how broad the board should be. Default, if they say "just make it": the load-bearing views, **each expanded into its meaningful states** — the board exists to show states side by side. Omit states only meaningful at runtime (a live camera capture, an alarm firing) unless asked.

### 5. Build the canvas board (honouring canvas-rules + the HIG pass)

See `references/canvas-rules.md` — the non-negotiable board rules: board-not-device structure, the **painted** status bar (9:41 + Dynamic Island + home indicator), static screens, states as first-class frames, required labels, flow-order layout, restrained accent, and **Liquid Glass on the nav/control layer only** (use the shell's `.glass` material for tab bars / toolbars / sheets; keep content solid). Read it before writing any HTML.

Start from `assets/shell.html`, which bakes in the board, pan/zoom, the device mock, the label markup, and the `connect()` connector helper. For each view + state, copy a frame block and fill `.content`, applying the iOS-idiomatic components the HIG pass settled on. Lay frames out in flow order (left-to-right within a flow, new flow on a new row) with generous gutters, and draw `connect(fromId, toId, label)` arrows only for transitions in your core flow.

Give every frame a **stable screen ID** (`canvas-rules.md` → "Every frame gets a stable screen ID"): the DOM id is `screen-<uid>` and the label shows the same `<uid>` as a click-to-copy badge, where `<uid>` is a short unique slug like `home-default`. This is what makes the board addressable — the user reads an id off a mockup and asks you to improve exactly that screen, and you grep `screen-<uid>` to edit just that frame.

### 6. MANDATORY — render the board and fix what you see

Writing valid HTML is not the same as a good board. **Before reporting, render `screens.html` and look at the actual pixels** — markup that parses can still produce a clipped ring value, lists that look like floating cards, text overlapping an arc, a sheet that runs off-screen. You cannot catch these without looking.

Render with headless Chrome (works even when browser MCP tools are disconnected):

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1600,1000 --screenshot=/tmp/board.png "file:///ABS/PATH/screens.html"
```

The page auto-`fitAll()`s on load, so one shot frames the whole board. To inspect one screen, crop with `sips --cropToHeightWidth H W --cropOffset Y X /tmp/board.png --out /tmp/crop.png` and Read the PNG. **Then iterate**: fix each visual defect, re-render, look again — loop until the board is genuinely great, not merely valid. Delete scratch PNGs when done. Do not report the board as finished until you have eyeballed a render and the issues in `canvas-rules.md` → "Visual pitfalls to check in the render" are clean.

### 7. Write the file and report

`screens.html` is already written; summarize for the user:

- The idea as you understood it (core job, primary user, tone) — so they can correct a misread
- **The HIG decisions you applied** (3–6 bullets, with what apple-hig-expert recommended and how it changed the design) — this is the proof the mandatory step ran
- Which views were rendered, and which states of each; which you omitted and why
- Any assumptions you made to fill gaps the idea left open
- That each frame has a **screen ID** shown on its label (click to copy) — so they can ask you to refine one screen by id (e.g. "tighten up `arm-success`") and you'll edit just that frame
- Anything trivial to add in a second pass

Keep the summary under 15 bullets.

## Reference material

Read these only when you need them — they aren't free to pull into context.

- `references/idea-to-screens.md` — how to go from a free-form idea to a designable screen plan (deriving core job, tone, views, states, flows) and how to frame the apple-hig-expert review. Read in step 2. ~50 lines.
- `references/canvas-rules.md` — the non-negotiable board rules (board structure, painted status bar, static screens, states-as-frames, labels, flow layout, connectors, restraint) plus the visual pitfalls to check in the render. Read before writing any HTML. ~85 lines.
- `references/example.html` — a real board built with this skill: a few screens of one idea rendered as static frames with multiple states and connectors. Consult for concrete patterns (frame placement, the device mock, drawing a connector). ~300 lines — only open when a specific question sends you there.
- `assets/shell.html` — minimal boilerplate with the board, pan/zoom, device mock, label markup, and `connect()` helper baked in. Start here. ~230 lines.

## What to avoid

- **Skipping or faking the HIG pass.** It is mandatory and must be **grounded in Apple's live docs with citations**. Drawing screens straight from the idea — or proceeding on convention/memory because the xcode MCP isn't connected — is the defining failure of this skill. If live HIG grounding isn't possible, **stop** (see step 3), don't guess.
- **Making the screens clickable.** No in-screen routing, no tap handlers, no form state. The only interactivity is canvas pan/zoom/fit. If you're writing `showView()`, you want `prd-to-html-prototype`.
- **Omitting the status bar.** On a static mock the 9:41 bar + Dynamic Island are *expected* — leaving them off makes the screen look like a bare web page.
- **Unlabelled frames** or **a dense uniform grid in random order.** Every frame gets `view name · state`; lay them in flow order with breathing room.
- **Collapsing states.** The board's whole value is showing default / empty / error / success side by side.
- **Inventing scope the idea doesn't imply** — don't bolt on onboarding, settings, social, or monetization screens unless the idea calls for them. Ask first.
- **Emoji / gradients / left-border accent stripes / accent on every surface** — AI-design tells; keep the restraint.
- **Liquid Glass on content, or glass-on-glass.** Glass is for the floating nav/control layer only (tab bars, toolbars, sheets); content stays solid, and never nest `.glass` in `.glass`. "Glass everywhere" is the canonical Liquid Glass misuse — see `canvas-rules.md`.
- **Reading `references/example.html` by default.** ~300 lines. Open only for a specific question the shell doesn't answer.
