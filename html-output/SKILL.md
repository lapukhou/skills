---
name: html-output
description: Produce single-file, self-contained `.html` artifacts in the "unreasonable effectiveness of HTML" visual language — ivory paper background, clay accent, serif headings + sans body + mono labels, 1.5px borders, restful spacing, hand-drawn inline SVG. Use this skill whenever the user wants the *output of a thinking task* delivered as an HTML page instead of markdown: plans, code reviews, PR writeups, status reports, post-mortems, design system pages, slide decks (arrow-key navigable), explainers with collapsibles, flowcharts, SVG figure sheets, side-by-side option comparisons, clickable prototype flows, animation sandboxes, throwaway editors (triage boards, flag toggles, prompt tuners with copy/export buttons), and similar browser-readable documents. Trigger on phrases like "make an HTML page for…", "give me this as an HTML artifact", "I'd rather read this in a browser", "turn this into an .html", "build a status report HTML", "side-by-side HTML comparison", "slide deck of this", "explainer page", "I want to skim this, make it HTML", "open in browser", "single-file html", "browser-readable doc", "ivory/clay style", "Thariq's HTML style" — even when the user doesn't explicitly say "artifact". Strongly prefer this skill over plain markdown whenever the content has spatial structure (diffs, diagrams, timelines, side-by-side options, comparison tables, multiple states of one thing) that markdown would flatten. Skip for: generic frontend product UI (use `frontend-design`), Tailwind/Bootstrap/shadcn projects, neon or maximalist visual styles, mobile app prototypes with device frames (use `huashu-design` or `prd-to-html-prototype`), and code that ships as part of a real web app rather than a one-off artifact.
---

# html-output

This skill produces a single self-contained `.html` file in one specific visual language: the "unreasonable effectiveness of HTML" style. The point is not "make a webpage" — it's "deliver the *output of a thinking task* in a format you'd actually read instead of skim."

## When this is the right format

Reach for HTML over markdown when the content has **spatial information that markdown flattens**:

- Multiple options laid next to each other so the user can point at one
- A diff with margin notes and severity tags
- A module drawn as boxes and arrows
- A timeline of an incident with log excerpts
- Side-by-side mockup variants
- A swatch sheet of design tokens
- A slide deck the user can arrow-key through in a meeting
- An interactive editor the user can play with and then export from
- An explainer with collapsibles, tabs, and a glossary in the margin

When in doubt, ask: "would the reader's eyes have to move *up and down* to compare things that should be side-by-side?" If yes, this skill is right.

## What the output is, mechanically

One `.html` file. No build step. No external CSS or JS. No CDN scripts unless the user explicitly asks. Opens in any browser by double-clicking. The file is the deliverable.

Save it with a descriptive kebab-case name: `pr-247-review.html`, `q4-status.html`, `rate-limiting-explainer.html`. If the user gave you a directory, save it there. Otherwise ask, or default to the current working directory.

### Inlining images (and other binary assets)

"Self-contained" extends to images. If the project has images on disk (an `images/` folder, screenshots the user dropped in, downloaded assets), **do not reference them as `<img src="images/foo.png">`** — that breaks the single-file promise the moment the `.html` is emailed, AirDropped, or moved. Inline every binary asset as a `data:` URI:

```html
<img src="data:image/png;base64,iVBORw0KGgo…">
```

How: read the file's bytes, base64-encode, prefix with `data:<mime>;base64,`. In Python:

```python
import base64, mimetypes, pathlib
p = pathlib.Path("images/foo.png")
mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
b64  = base64.b64encode(p.read_bytes()).decode("ascii")
uri  = f"data:{mime};base64,{b64}"   # → put this in src="…"
```

Same technique works for SVG (`image/svg+xml`), GIF (`image/gif`), fonts (`font/woff2`), PDF (`application/pdf`), small audio/video clips. base64 inflates payload by ~33% — for a handful of UI screenshots this is invisible; for a 50 MB asset bundle it produces a ~67 MB file. Both are fine for a deliverable a human opens once; if the asset library is hundreds of MB, surface that to the user before bundling.

If the input is already inline SVG (the family's preferred diagram format), keep it inline — no need to wrap it as a data URI.

This rule overrides any temptation to "just leave the images alone next to the HTML." The skill's contract is *one file, double-click anywhere, works.* External image refs violate that contract.

### Multi-page bundles

The default is one page = one `.html`. But sometimes the deliverable is structurally multi-page (a small course, a multi-section playbook, several side-by-side option-pages a reviewer should click between). When that's what the user asked for, *still* ship one file: every page becomes a `<section class="route" data-route="<slug>">`, internal links are rewritten to `href="#<slug>"`, and a ~12-line router script toggles `display` on hashchange. All images stay inlined as data URIs. Result: one self-contained `.html` that behaves like a small site with no server, no MHTML, no zip — just open and click.

Don't reach for MHTML for this. Chrome's MHTML support is single-document oriented; multi-document MHTML opens as a white screen in practice. Single-file HTML with a hash router and inlined assets is the robust path.

## Finding the right recipe (do this first)

There are **20 source HTML files** at `/Users/lapukhou_icloud/.claude/skills/html-output/sources/` that define this visual family. Each has been catalogued as a per-source recipe at `references/recipes/NN-*.md`. **Before writing anything, look up the closest match.** Freestyling drifts off-family; mirroring a real source stays on-family.

The lookup tool is `references/INDEX.md` — a grep-friendly wiki with a master table, an "intent → recipe" map, and several pivot tables (by category, by interactivity, by page width). It is your search engine. Always check it first.

### The 4-step lookup workflow

1. **Open `references/INDEX.md`.** Skim the master table or grep it for keywords from the user's brief (`grep -i "timeline" references/INDEX.md`, `grep -i "compare" ...`, `grep -i "deck\|slide" ...`). The INDEX is structured so a single grep usually narrows to 1–3 candidate recipes.

2. **Open the matched recipe file(s)** at `references/recipes/NN-<slug>.md`. Each one tells you the page width, section order, distinctive design moves, interactivity, and pitfalls. If two recipes look close, read both and pick — or steal sections from each (the family permits it).

3. **Open the actual source HTML** at `/Users/lapukhou_icloud/.claude/skills/html-output/sources/NN-<filename>.html` for the worked example. This is your "mirror" — look at the real CSS variable usage, the real component structure, the real SVG technique. You do not need to read all of it, just the parts relevant to what you're building.

4. **Start from `assets/starter.html`** for the page shell and tokens. Layer in the recipe's section order. Lift specific components from the source HTML when you want to match its exact look.

### When the user's brief doesn't fit cleanly

- **Brief spans two recipes** (e.g. "a status report *with* a side-by-side comparison of two options"): pick a primary recipe for the page shell, lift the comparison block from a comparison recipe. Tell the user briefly which two you combined.
- **No source perfectly matches** (e.g. "a calendar artifact"): fall back to `references/recipes-generic.md` for the abstract pattern, then improvise inside the family's visual language. Cite which generic pattern you adapted.
- **The brief is small enough to skip the lookup** (e.g. "just one paper card with a title and three bullets"): you can write it directly from the starter — but at least eyeball INDEX.md to confirm there isn't a closer source.

### Search examples

| User brief | grep into INDEX | likely matches |
|---|---|---|
| "weekly engineering update with stats" | `grep -i "status\|weekly\|stats"` | recipes/11-status-report.md |
| "post-mortem with a timeline" | `grep -i "timeline\|incident\|post-mortem"` | recipes/12-incident-report.md |
| "review my PR" | `grep -i "diff\|review\|pr"` | recipes/03-code-review-pr.md or recipes/17-pr-writeup.md |
| "compare three approaches" | `grep -i "compare\|options\|side-by-side"` | recipes/01-exploration-code-approaches.md |
| "kanban / triage board" | `grep -i "board\|kanban\|drag"` | recipes/18-editor-triage-board.md |
| "explain rate limiting" | `grep -i "explain\|explainer\|collapsible"` | recipes/14-research-feature-explainer.md |

The INDEX has more pivots than the table above — by interactivity, by page width, by category. Use whichever is fastest given the brief.

## The visual language

This style is specific. Copy these tokens into every artifact — they're what makes the output recognizably part of this family.

### Color tokens

```css
:root {
  --ivory:    #FAF9F5;  /* page background — always */
  --paper:    #FFFFFF;  /* cards, panels — sit on ivory */
  --slate:    #141413;  /* primary text, inverted slides */
  --clay:     #D97757;  /* the accent — links, emphasis, one color in charts */
  --clay-d:   #B85C3E;  /* clay hover / pressed */
  --oat:      #E3DACC;  /* warm secondary fill */
  --olive:    #788C5D;  /* cool secondary — "good" state, alt accent */
  --rust:     #B04A3F;  /* "bad" state, deeper than clay */

  --gray-100: #F0EEE6;  /* very subtle band */
  --gray-200: #E6E3DA;
  --gray-300: #D1CFC5;  /* the workhorse border color */
  --gray-500: #87867F;  /* muted body / mono labels */
  --gray-700: #3D3D3A;  /* secondary body text */
}
```

The accent is **clay alone**. Don't reach for a second accent unless you need a paired "good vs. bad" or "before vs. after" — then olive (good) and rust/clay (bad/now). One accent doing one job per page; everything else is paper, ivory, slate, and grays.

### Type tokens

```css
:root {
  --serif: ui-serif, Georgia, "Times New Roman", Times, serif;
  --sans:  system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  --mono:  ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace;
}
```

**Three roles, never mixed:**

- **Serif** — headlines, titles, big numbers. Weight `500`, never `700`. Letter-spacing `-0.01em` to `-0.018em` (tight, especially on big sizes). Use `clamp(38px, 5.4vw, 62px)` for hero h1, ~24–30px for section h2.
- **Sans** — body. Line-height `1.55–1.6`, body size 14–16px. Default text color is slate; secondary body is `--gray-700`.
- **Mono** — small labels: eyebrows above titles, filenames, repo paths, tags, numeric IDs, key-cap-style hint text. Always 10–12px, uppercase or normal case depending on use, letter-spacing `0.06em–0.12em` for uppercase eyebrows.

The italicized word in a headline is a recurring move: `<h1>The unreasonable <em>effectiveness</em> of HTML</h1>` with `em` colored `--clay`. Use it sparingly — once per page maximum.

### Borders, radii, spacing

- **Borders are 1.5px**, not 1px. `border: 1.5px solid var(--gray-300)`. The half-pixel is part of the texture.
- **Radii**: 4px (chips), 8px (rows), 12–14px (panels/cards), 999px (pills, toggles, capsule buttons).
- **Spacing is generous.** Page padding is 48–80px top, 24–32px side. Section gaps are 48–72px. Inside panels, 18–28px padding. The aesthetic is "this document has room to breathe."
- **Page widths**: 760px for prose-heavy (reports, explainers), 860–920px for mixed content (code reviews, plans), 1120–1180px for grids and editors. Never full-width.

### The eyebrow pattern

A small mono uppercase label *above* the headline, often with a short colored bar before it:

```html
<div class="eyebrow">Engineering · Week 11</div>
<h1>Birchline status</h1>
```
```css
.eyebrow {
  font-family: var(--mono);
  font-size: 12px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--gray-500);
  display: flex; align-items: center; gap: 12px;
  margin-bottom: 18px;
}
.eyebrow::before {
  content: ""; width: 24px; height: 1.5px; background: var(--clay);
}
```

This is the single most identifiable pattern of the family. Use it on most artifacts unless the format actively rejects it (e.g. a deck title slide that has its own personality).

### Inline SVG, hand-drawn feel

Diagrams, thumbnails, icons — all inline SVG. Strokes are `2–2.5px`, `stroke-linecap: round`, `fill: none` for line work. When you need filled shapes, reach for `--oat`, `--olive`, `--clay`, `--gray-300`. Avoid drop shadows on SVG — the family is flat. A faint card shadow on hover is OK (`0 10px 30px rgba(20,20,19,.10)`), nothing else.

### Diagram craft (the two rules that break the most)

These are the failures that show up repeatedly in AI-generated diagrams. Run through both before declaring a diagram done.

1. **Every colored accent must encode a specific role.** Before you draw a clay/olive/rust bar, dot, or fill on a node, complete the sentence *"this mark means ___ at this point in the diagram."* If the answer is "it's just decoration," remove it. A clay bar on a contestant node *before* any judgment encodes nothing — it's the same mistake as splattering clay everywhere on a page. The accent's position should match its meaning: winner-bars belong on the verdict node, not on the contestants at the fork.

2. **Connector lines must not overlap labels.** After placing each label, mentally trace every connector that passes nearby. For Bézier curves, sketch the midpoint mentally and check whether it lands in the label's bounding box. If a line crosses a label, fix it: reroute the line, move the label to a non-overlapping spot, or place a small ivory `<rect>` under the text as a "knock-out" tile. Fork/merge labels belong *between* the splitting paths, not on the path of either.

The pre-render check: scan each diagram as a reader would. Can you name what every non-gray color is doing on this specific diagram? Does any line cross any label? Is anything pinned to the viewBox edge? If you say no to all three, ship it.

### Hover/transition restraint

`transition: 120–160ms ease`. Cards lift `translateY(-3px)` and gain a soft shadow on hover, borders shift from gray to slate. Pills/buttons darken or fill on hover. Nothing bounces, nothing pulses. The interaction model is **calm.**

### Responsive sanity (the non-negotiable)

The artifact must render correctly at **three viewport sizes you should mentally test for**: ~1440px (desktop), ~1024px (small laptop), and ~768px (narrow window or zoomed-in browser). Specific rules:

- **Cap page max-width at 960–1040px for most artifacts.** Use 1120–1180 only when the recipe genuinely needs it (editor surfaces, side-by-side 3-column comparisons). Anything wider than 1180 is almost always wrong.
- **Inside inline SVGs, leave breathing room.** Position important content between ~6% and ~94% of the viewBox dimensions. Labels right against the viewBox edge are guaranteed to clip on narrower renders.
- **SVG sizing CSS is fixed.** Every inline SVG: `width: 100%; height: auto; display: block;`. The `<svg>` element itself relies on `viewBox` + the implicit `preserveAspectRatio="xMidYMid meet"`. Never set explicit `width="…"` or `height="…"` attributes on the `<svg>` tag.
- **Diagrams that have to be wide must reflow or scroll.** Either drop to a stacked layout via media query below ~880px, or wrap the canvas in `overflow-x: auto` so the user can scroll horizontally. **Silently clipping content is the worst outcome** — a horizontal scrollbar is better than a missing node.

## What this skill is NOT

If you find yourself writing any of these, stop and use a different skill:

- A Tailwind class — this skill is hand-written CSS in a `<style>` tag at the top of the file
- A neon, gradient-heavy, "AI landing page" look — wrong family entirely
- A real production app component — use `frontend-design`
- A mobile app screen with a device frame — use `huashu-design` or `prd-to-html-prototype`
- Multiple files, a `package.json`, or an `index.html + style.css` split — this is one file
- Imported web fonts (Google Fonts, etc.) — system stacks only, the warmth comes from Georgia + system-ui + a tight palette

## How to actually write one

1. **Run the lookup** (the section above). Find the closest source recipe in `references/INDEX.md`, open the recipe file at `references/recipes/NN-*.md`, and open the source HTML at `/Users/lapukhou_icloud/.claude/skills/html-output/sources/NN-*.html` so you have a real worked example to mirror.

2. **Start from the starter skeleton.** Read `assets/starter.html` — it has the `:root` tokens, body baseline, the eyebrow class, and the page wrapper already wired. Copy it as your starting point so you don't reinvent the foundation each time. Adjust `max-width` and padding per the recipe.

3. **Write content first, then style.** Get the user's content into semantic HTML (`header`, `section`, `h1/h2`, `table`, `ul`, `figure`/`figcaption`). Then layer the visual system on top. The danger is producing a beautiful empty shell — the artifact's value is the actual content the user needed rendered well.

4. **Use the user's real voice.** If they wrote casually, write casually. If they used domain jargon, keep it. Don't sanitize their text into corporate prose — these artifacts work because they preserve the source's specificity.

5. **One accent, one job.** Pick what the clay color is doing on this page (e.g. "marks deltas in the status report", "highlights the chosen option in the comparison", "is the link color and nothing else") and stick to it. The minute clay starts meaning three different things, the artifact loses clarity.

6. **Real data over lorem ipsum.** If the user gave you content, use it. If they gave you a structure but no content, invent *plausible specific* content (real-sounding repo names, real-sounding ticket IDs, real-looking timestamps) — never `Lorem ipsum` and never generic "Item 1 / Item 2". Plausible specificity is what makes the artifact feel like a real document.

## When the user gives a vague brief

If the user says something like "make an HTML page about X" without specifying which artifact type, infer from the content:

- Content is a comparison of N things → side-by-side exploration / option-comparison layout
- Content is a list of "what shipped, what didn't, what's next" → status report
- Content is a sequence of events with timestamps → incident / post-mortem timeline
- Content is "explain this concept" → research explainer with collapsibles + glossary
- Content is a diff or change description → code-review / PR layout
- Content is a flow or decision tree → flowchart
- Content the user wants to *interact with* and export → custom editor

State your read briefly ("I'll lay this out as a status report — clay deltas, white panels on ivory, one chart") and proceed. Don't ask three questions before drawing — show, then iterate.

## Reference files

Files are listed in **read order** — the order you typically open them when building an artifact.

- `references/INDEX.md` — **the wiki / search engine.** Master table of all 20 source recipes, plus pivot tables by intent, category, interactivity, and page width. Always open this first to find the right recipe. Designed to be grep-friendly.
- `references/recipes/NN-<slug>.md` — **20 per-source recipes**, one for each example in `/Users/lapukhou_icloud/.claude/skills/html-output/sources/`. Each tells you the page width, section order, distinctive design moves, interactivity, and pitfalls for that specific artifact. Open the one(s) INDEX pointed you to.
- `/Users/lapukhou_icloud/.claude/skills/html-output/sources/NN-<slug>.html` — **the actual source HTML** the recipe describes. Open this for the worked example: real CSS variable usage, real component structure, real SVG technique. Mirror what you see; don't re-derive.
- `assets/starter.html` — the ~175-line skeleton with the `:root` tokens, body baseline, eyebrow class, panel/pill classes, and a single section ready to fill. Start every new artifact from this.
- `references/tokens.md` — the full token list (colors, fonts, radii, spacing scale, shadow values, SVG classes) in copy-pasteable form. Open this when you need a value you don't remember.
- `references/recipes-generic.md` — **fallback only.** Abstract pattern guidance per artifact family (status, comparison, deck, etc.) for cases when no single source recipe fits and you're synthesizing. Cite which generic pattern you used when you fall back to this.

## A note on judgment

This skill defines a strong visual language because the family looks coherent when many artifacts share these tokens. But the family is also playful at the margins — the index page tilts its hero panels at funny angles, the slide deck has invert variants, the editor has a sticky toolbar that breaks the page-padding rhythm. Treat the tokens as *non-negotiable* and the layouts as *suggestions you can deviate from when the content asks for it.* The worst output is a rigid, color-by-numbers page that hits every token but bores the reader; the second-worst is one that abandons the language and looks like a different skill made it.
