# INDEX — recipe wiki for html-output

The lookup tool. Twenty recipes, one per source HTML at `/Users/lapukhou_icloud/.claude/skills/html-output/sources/`. Each recipe has been distilled into a file at `recipes/NN-<slug>.md`. This INDEX is the search engine — open it first, decide which recipe(s) to drill into, then go read those.

## How to search

Three patterns work well:

1. **Grep by keyword.** `grep -i "timeline\|incident" INDEX.md` narrows to the 1–3 recipes that mention the term. The trigger lists below are written to match real user phrasings, not abstract labels.
2. **Pivot by axis.** If you know the artifact is interactive, jump to *By interactivity*. If you know it's a single short report, jump to *By page width*. If you know what *family* it belongs to, jump to *By category*. The same 20 recipes show up in each pivot.
3. **Match by intent.** *Intent → recipe* is the most useful pivot when the user described what they want to do but didn't name the artifact type. Browse the left column; the right column points at the recipe file.

Don't read every recipe. Read INDEX, find 1–3 candidates, open only those.

---

## Master table — all 20 recipes

| ID | Recipe | Category | Density | Interactivity | Width | Use it when… |
|----|--------|----------|---------|---------------|-------|--------------|
| 01 | [Three code approaches](recipes/01-exploration-code-approaches.md) | Exploration | medium | none | 1360 | comparing 2–3 ways to solve the same code problem |
| 02 | [Visual design directions](recipes/02-exploration-visual-designs.md) | Exploration | medium | light-toggles | 1240 | three UI directions rendered live, side by side |
| 03 | [Annotated PR review](recipes/03-code-review-pr.md) | Code Review | high | none | 920 | diff with margin notes, severity tags, file-by-file |
| 04 | [Code-walk explainer](recipes/04-code-understanding.md) | Code Review | high | light-toggles | 1080 | "explain this module" — call-graph + entry points |
| 05 | [Living design system](recipes/05-design-system.md) | Design | medium | none | 980 | tokens as swatches, type scale, spacing scale |
| 06 | [Component variants](recipes/06-component-variants.md) | Design | high | full-app | 1100 | every size/state/intent of one component, with live controls |
| 07 | [Animation sandbox](recipes/07-prototype-animation.md) | Prototyping | medium | full-app | 1080 | tune an easing/duration in isolation before wiring in |
| 08 | [Clickable flow](recipes/08-prototype-interaction.md) | Prototyping | medium | full-app | 1040 | 3–5 screens linked together — feel the interaction |
| 09 | [Arrow-key slide deck](recipes/09-slide-deck.md) | Decks | low | full-app | 780 (per slide) | a deck without Keynote — one HTML file |
| 10 | [SVG figure sheet](recipes/10-svg-illustrations.md) | Diagrams | medium | light-toggles | 760 | inline diagrams for a doc/blog post, copy-out one by one |
| 11 | [Weekly status report](recipes/11-status-report.md) | Reports | high | none | 860 | shipped / slipped / chart / carryover — Monday read |
| 12 | [Incident post-mortem](recipes/12-incident-report.md) | Reports | high | none | 820 | timeline + log excerpts + follow-up checklist |
| 13 | [Annotated flowchart](recipes/13-flowchart-diagram.md) | Diagrams | medium | full-app | 980 | deploy/CI pipeline as boxes & diamonds, clickable steps |
| 14 | [Feature explainer (how X works)](recipes/14-research-feature-explainer.md) | Research | high | light-toggles | 1100 | internal docs with TL;DR + collapsible steps + tabs + FAQ |
| 15 | [Concept explainer](recipes/15-research-concept-explainer.md) | Research | medium | full-app | 1100 | teach a concept with a live demo + glossary |
| 16 | [Implementation plan](recipes/16-implementation-plan.md) | Exploration | high | none | 1120 | milestones + data flow + mockups + risk table |
| 17 | [PR writeup for reviewers](recipes/17-pr-writeup.md) | Code Review | high | light-toggles | 1040 | author-side: motivation, before/after, where to focus |
| 18 | [Triage board](recipes/18-editor-triage-board.md) | Custom Editor | high | full-app | 1180 | drag tickets across Now/Next/Later/Cut, copy as markdown |
| 19 | [Feature-flag editor](recipes/19-editor-feature-flags.md) | Custom Editor | high | full-app | 1080 | toggle flags, dependency warnings, copy diff of changed keys |
| 20 | [Prompt tuner](recipes/20-editor-prompt-tuner.md) | Custom Editor | high | full-app | 1180 | editable template + variables + live sample re-render |

---

## Intent → recipe

What did the user say they want to do? Find the left-column phrasing closest to their brief.

| If the user wants to… | Read |
|---|---|
| Compare N options of anything (code, design, approach) | `recipes/01-exploration-code-approaches.md`, or `02` if it's visual options |
| Turn a chosen option into a plan to hand off | `recipes/16-implementation-plan.md` |
| Review a PR with margin notes & severity tags | `recipes/03-code-review-pr.md` |
| Write a PR description (author-side) | `recipes/17-pr-writeup.md` |
| Explain an unfamiliar codebase / module | `recipes/04-code-understanding.md` |
| Render design tokens as swatches | `recipes/05-design-system.md` |
| Show every state of one component | `recipes/06-component-variants.md` |
| Tune a CSS animation in isolation | `recipes/07-prototype-animation.md` |
| Wire a few screens together to "feel" a flow | `recipes/08-prototype-interaction.md` |
| Build a deck, arrow-keys navigable, no Keynote | `recipes/09-slide-deck.md` |
| Produce SVG figures for a doc/blog | `recipes/10-svg-illustrations.md` |
| Draw a process as boxes-and-arrows | `recipes/13-flowchart-diagram.md` |
| Write a weekly engineering status update | `recipes/11-status-report.md` |
| Write a post-mortem / incident report | `recipes/12-incident-report.md` |
| Explain how a feature works in this repo | `recipes/14-research-feature-explainer.md` |
| Teach a concept with a live demo | `recipes/15-research-concept-explainer.md` |
| Triage a backlog into Now/Next/Later/Cut | `recipes/18-editor-triage-board.md` |
| Edit a feature-flag config and export the diff | `recipes/19-editor-feature-flags.md` |
| Tune a prompt template against sample inputs | `recipes/20-editor-prompt-tuner.md` |

If your user's verb isn't in the left column, scan the *trigger keywords* in each recipe's frontmatter — `grep -l "kanban\|triage" recipes/*.md` is faster than re-reading the table.

---

## By category — the 9 families

The same families the source repo organizes itself by. Useful when the brief is named the artifact type explicitly ("status report", "deck", "explainer").

- **Exploration & Planning** — `01` Three code approaches · `02` Visual design directions · `16` Implementation plan
- **Code Review & Understanding** — `03` Annotated PR review · `04` Code-walk explainer · `17` PR writeup for reviewers
- **Design** — `05` Living design system · `06` Component variants
- **Prototyping** — `07` Animation sandbox · `08` Clickable flow
- **Decks** — `09` Arrow-key slide deck
- **Illustrations & Diagrams** — `10` SVG figure sheet · `13` Annotated flowchart
- **Research & Learning** — `14` Feature explainer · `15` Concept explainer
- **Reports** — `11` Weekly status report · `12` Incident post-mortem
- **Custom Editing Interfaces** — `18` Triage board · `19` Feature-flag editor · `20` Prompt tuner

---

## By interactivity

How much JS / live behaviour does the artifact need? Picking the right bucket up front prevents over-engineering a static doc or under-engineering an editor.

**No interactivity** (pure CSS + semantic HTML + inline SVG) — `01`, `03`, `05`, `11`, `12`, `16`

**Light toggles** (a single state switch, a tab control, a collapsible — small JS) — `02`, `04`, `10`, `14`, `17`

**Full mini-app** (drag/drop, live re-render, real-time controls, export buttons) — `06`, `07`, `08`, `09`, `13`, `15`, `18`, `19`, `20`

Editors (`18`, `19`, `20`) **must always end with an export button**. That's the contract — a custom editor that doesn't let the user get their work back out is useless.

---

## By page width

Page width is your first CSS decision. Pick the bucket that fits the content density.

**Narrow / prose-led (≤900px)** — for single-column long-scroll documents
- `10` SVG figure sheet (760)
- `09` Slide deck inner (780 inside 100vw)
- `12` Incident post-mortem (820)
- `11` Weekly status report (860)

**Mid (900–1000px)** — mixed content with one or two side elements
- `03` Annotated PR review (920)
- `05` Living design system (980)
- `13` Annotated flowchart (980)

**Wide (1000–1180px)** — grids, two-column layouts, or moderate dashboards
- `08` Clickable flow (1040)
- `17` PR writeup (1040)
- `04` Code-walk explainer (1080)
- `07` Animation sandbox (1080)
- `19` Feature-flag editor (1080)
- `06` Component variants (1100)
- `14` Feature explainer (1100)
- `15` Concept explainer (1100)
- `16` Implementation plan (1120)
- `18` Triage board (1180)
- `20` Prompt tuner (1180)

**Extra-wide (>1180px)** — true side-by-side comparison surfaces
- `02` Visual design directions (1240)
- `01` Three code approaches (1360)

---

## Common combinations

Real briefs sometimes need two recipes. Pick a primary for the page shell, lift specific blocks from the secondary.

- **Status report with a chart-heavy section** → primary `11`, lift the inline SVG bar-chart move from `10`
- **PR review with a process diagram of the new code path** → primary `03`, lift the flowchart move from `13`
- **Implementation plan with a side-by-side "options we considered" block** → primary `16`, lift the comparison columns from `01`
- **Explainer that ends in a clickable mini-flow** → primary `14`, lift the linked-screens move from `08`
- **Triage board that also previews the markdown it will emit** → primary `18`, add an inline preview panel; the export button stays the soul of the page

When you combine, **say so in the output** — a one-line note in the artifact's footer or the message to the user about which two recipes you mixed.

---

## Fallback — when no source fits

Some briefs don't map cleanly to any of the 20. Examples: calendars, gantt-style timelines, balance sheets, RFCs with structured proposal/decision sections.

When this happens:

1. Read `recipes-generic.md` for the abstract pattern that's closest in spirit. It has 11 generic recipes (status, comparison, deck, explainer, editor, …) that overlap with the 20 sources but stay at the pattern level.
2. Build the page from the starter, the closest generic pattern, and the relevant *parts* of source recipes (e.g. a calendar artifact might steal the table-with-colored-cells move from `05`'s spacing scale, the eyebrow rhythm from any recipe, and the dashed-divider section rule from `11`).
3. **Stay in the family.** Tokens from `tokens.md` are non-negotiable; 1.5px borders, serif h1 weight 500, mono eyebrows, ivory background, one accent doing one job — the rules don't bend for unfamiliar artifact types.

If the same off-family artifact comes up twice, that's a signal to add a 21st recipe — but ask the user before adding to the canon.
