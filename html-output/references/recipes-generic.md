# Recipes — per-artifact structural patterns

Each recipe is "what sections to lay out, in what order, with what scaffolding." None of these are rules — they're starting points that match the family's existing examples. Deviate when the content asks.

The tokens in `tokens.md` apply to everything below.

---

## 1. Status report (weekly / monthly)

**Reader's job:** skim on Monday morning, know what shipped, what slipped, where the chart is moving.

**Page width:** 760–860px. Plenty of room around prose.

**Section order:**
1. Header — eyebrow `Engineering · Week 11`, h1 (the team/project name), date range, repo path in mono on the right
2. Summary band — 3 or 4 stat cards across (Shipped / In flight / Blocked / On call), each with a serif big-number and a mono caption
3. Highlights — 3–5 bullets in a paper panel, each with a small colored dot (olive=shipped, clay=in flight, rust=blocked)
4. Optional small chart — a single panel, ≤ 200px tall, mono y-axis labels
5. Notes / risks — prose paragraphs
6. Next week — bulleted, mono task IDs in margin if relevant

**Gotchas:**
- Don't make the stat band 6 cards wide — 4 max, otherwise the eye gives up
- The chart is *small*. It's a sparkline-with-axes, not a dashboard panel.
- Use real-sounding numbers (847 ms p99, 12 PRs merged), not placeholders

---

## 2. Code review / annotated PR

**Reader's job:** scan a diff, find the comments, jump to risky files.

**Page width:** 920px.

**Section order:**
1. Header card — repo line in mono, h1 (PR title), submitter+reviewers row, status badge (Open/Merged), additions/deletions in `--olive` / `--clay`
2. TL;DR panel — 2–3 lines on what changed and why
3. Risk callouts — list of paper panels with a left bar in `--clay` or `--rust`, each summarizing a concern with a file:line link
4. File-by-file — collapsible `<details>` sections. Each section: filename in mono, summary, then a `<pre class="diff">` block. Inline margin comments rendered as floated paper notes connected to the diff line with a dashed `--clay` arrow.
5. Decision — "Approve / request changes / hold" with reasoning

**Diff rendering:**
```html
<pre class="diff">
<span class="line ctx">  func handleRequest(req: Request) {</span>
<span class="line del">-   logger.log(req.url)</span>
<span class="line add">+   logger.log("req", req.url, req.headers)</span>
<span class="line ctx">  }</span>
</pre>
```
With CSS for `.add` (olive bg @ 14%, olive left bar) and `.del` (clay bg @ 14%, clay left bar). Always show 2–3 lines of context per hunk.

---

## 3. Implementation plan

**Reader's job:** "what are we building, in what order, where's the risk."

**Page width:** 920–1120px.

**Section order:**
1. Hero — eyebrow `Plan · Auth rewrite`, h1, one-paragraph TL;DR
2. Milestones — horizontal timeline of 3–6 dots, each labeled with date and milestone name, connected by an `--gray-300` line, current milestone marked with `--clay`
3. Data flow / architecture — one inline SVG diagram, boxes-and-arrows
4. Mockups — small embedded screenshots or HTML mocks if relevant, side-by-side
5. The risky code — a `<pre>` of the trickiest function with `<aside>` notes pointing in
6. Risk table — 2-column: Risk / Mitigation, alternating ivory and `--gray-100` rows
7. Open questions — bulleted, each with a `?` mono badge

---

## 4. Slide deck

**Reader's job:** arrow-key through it in a meeting.

**Page width:** full viewport.

**Mechanics:**
```css
body { scroll-snap-type: y mandatory; }
.slide { width: 100vw; height: 100vh; scroll-snap-align: start; scroll-snap-stop: always; }
.slide.invert { background: var(--slate); color: var(--ivory); }
```
Arrow keys via a 10-line JS at the bottom: keydown handler that scrolls to next/prev `.slide`.

**Slide types in the family:**
- Title — eyebrow, oversized serif h1, optional `<em>` clay highlight
- Section divider — invert (slate bg), big serif number "02" and a section title
- Text — h2 + 3–5 bullets, generous spacing
- Chart — h2 + an inline SVG chart that takes 60% of the slide
- Comparison — h2 + two paper panels side by side, one with a `--clay` left bar marking "the call"
- End — invert, big serif "Thanks" or a single question

Don't try to cram. One idea per slide. The deck is short — 8–14 slides usually.

---

## 5. Explainer (research / concept / feature)

**Reader's job:** learn the thing, follow links, refer back.

**Page width:** 760px (single column) or 920px with a margin glossary column.

**Section order:**
1. Header — eyebrow, h1, one-paragraph TL;DR in a paper panel with `--clay` left bar
2. Body — `<details>` collapsibles for each step or sub-topic
3. Inline diagrams — SVG figures inside `<figure>` with `<figcaption>` in mono
4. Tabbed code — small JS to switch between e.g. Python / JS / curl examples
5. Comparison table — when a concept has variants
6. Glossary — floats in the right margin (`position: sticky; top: 24px`) on wide screens, collapses to bottom on narrow

**Collapsible pattern:**
```html
<details>
  <summary><span class="step-n">01</span> The request hits the rate limiter</summary>
  <p>...</p>
</details>
```
Default open the first one, collapsed for the rest. Custom arrow with `summary::before` content.

---

## 6. Incident / post-mortem

**Reader's job:** see the timeline, understand the cause, check the follow-ups.

**Page width:** 760–860px.

**Section order:**
1. Header — eyebrow `Incident · INC-2031`, h1, severity badge, duration, customer impact line
2. TL;DR panel — 2–3 lines, what broke and what we did
3. Timeline — vertical, left column = time in mono, right column = event. Dots colored by severity (`--gray-300` = info, `--clay` = warning, `--rust` = fire, `--olive` = recovery). Connected by a thin vertical line.
4. Contributing factors — paragraphs grouped by cause
5. What worked / what didn't — two columns
6. Follow-ups — checklist, each with owner and date

The timeline is the visual centerpiece. Don't bury it.

---

## 7. Side-by-side options (exploration)

**Reader's job:** compare N approaches at a glance, point at one.

**Page width:** 1120px so 3 columns fit.

**Layout:**
```html
<div class="options">
  <div class="opt">…</div>
  <div class="opt">…</div>
  <div class="opt chosen">…</div>
</div>
```
- `.opt` — paper card, full equal-height column
- `.opt.chosen` — same card but with `border-color: var(--slate)` and a small `--clay` "chosen" pill in the corner
- Each option has the same internal structure (h3, summary, pros/cons list, code snippet if applicable, footer with trade-off summary)
- Critical: the columns must be **directly comparable** — same section order, same labels, only the content differs

---

## 8. SVG figure sheet / illustrations

**Reader's job:** review the figures for a blog post, copy one out.

**Page width:** 760px, single column.

**Structure:**
- Header — h1 + lead, post title in mono meta
- For each figure: `<figure>` with the SVG inside a `.canvas` (1px gray-300 border, 12px radius, ivory bg), `<figcaption>` below with figure number in mono and a one-line caption
- Generous spacing between figures (72px)
- Optionally a "copy SVG" button per figure

SVG itself: hand-drawn feel (see tokens.md SVG section). 2.5px strokes, round caps, oat/olive/clay fills sparingly.

---

## 9. Flowchart / diagram

**Reader's job:** see a process as a graph, understand decision points.

**Page width:** 1120px.

**Mechanics:** one big `<svg>` with hand-positioned `<rect>` and `<path>` elements. Don't use Mermaid — the rendered output doesn't match the family. Hand-draw it.

**Conventions:**
- Process step — paper rect, 1.5px slate border, serif label inside
- Decision diamond — `<path>` with `--oat` fill and gray-500 stroke
- Terminal (start/end) — pill-shaped paper rect with slate border
- Arrow — `<line>` or `<path>` in `--gray-500`, with a `<polygon>` arrowhead, 2.5px stroke
- "Happy path" — colored in `--clay`
- "Error path" — dashed line in `--rust`
- Annotations — small floating paper labels with a leader line

A footnote/legend below the SVG explains the color coding in mono.

---

## 10. Custom editor / interactive tool

**Reader's job:** play with the thing, then export what they did.

**Page width:** 1120–1180px.

**Required pieces:**
1. Header with eyebrow + h1 + one-line description
2. **Sticky toolbar** — bottom-bordered, with a `--mono` keyboard hint on the left and one or two pill buttons on the right. The **primary button is always a copy/export** (slate background, ivory text, pill shape).
3. The editor surface — depends on the tool (kanban columns, toggle list, prompt template, etc.)
4. A "what you'll get" preview when relevant — paper panel showing the markdown/json/diff that the copy button will produce

**Export button states:**
```css
.btn-primary { background: var(--slate); color: var(--ivory); /* … */ }
.btn-primary.copied { background: var(--olive); border-color: var(--olive); }
```
Toggle the `.copied` class for 1500ms after click. The button briefly says "Copied!" then reverts.

**The non-negotiable:** an editor that doesn't let the user *get their work back out* is useless. Always end with an export.

---

## 11. Design system page

**Reader's job:** see the tokens, copy values, browse component variants.

**Page width:** 920–1120px.

**Section order:**
1. Header — repo line, h1, one-line philosophy statement
2. Color tokens — grid of swatches. Each swatch: 22×22 colored square + mono hex code + mono variable name. Group by family (surfaces / accents / grays).
3. Type scale — list of sample words at each scale step, with mono labels showing px values
4. Spacing — bars at each step, labeled
5. Components — for each component, a paper panel containing all its variants in a horizontal row, with a mono label per variant
6. Optionally a "code" block showing the import

Click-to-copy on swatches and tokens is a nice-to-have, not required.

---

## Closing notes

When in doubt about which recipe fits, look at the user's content shape, not at what they called it. A "report" that's really a list of regressions is a status report; a "report" that's really a sequence of events is an incident timeline. The shape of the content tells you the recipe.
