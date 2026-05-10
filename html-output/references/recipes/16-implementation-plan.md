---
id: 16
slug: implementation-plan
source: 16-implementation-plan.html
title: Implementation plan with milestones, data flow, mockups, risks
category: Exploration
density: high
interactivity: none
triggers: implementation plan, build plan, project plan, milestones, data flow, risks and mitigations, open questions, ship plan, technical plan, slice plan
---

# Implementation plan with milestones, data flow, mockups, risks

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/16-implementation-plan.html`

## When to reach for this

User says something like:
- "Write a thorough implementation plan for comment threads on task cards."
- "Plan this feature in slices, include data flow diagram, mockups, risks, open questions."
- "Spec out the build, easy to skim on a phone."

## Page

- Max-width: 1120px
- Padding: 56px top / 32px sides / 120px bottom
- Body width vibe: wide single-column with two-column sub-grids inside sections

## Section order

1. `header.page-head` — eyebrow, H1, prompt-box quoting the user's brief
2. `.summary` strip — 4 `.cell` stat cards (Effort, Surfaces touched, New tables, Feature flag) with k/v pairs; one cell accented
3. `section 01 Milestones` — numbered serif H2 with mono `01` chip. Vertical list of `.milestone` rows: when (Week 1 · Mon-Tue), dot + connecting line column, body with H3 + prose + tag chips
4. `section 02 Data flow` — sec-head, intro prose, `.diagram` panel with a wide SVG showing boxes/arrows in two semantics: solid gray (request path) + dashed clay (realtime fan-out), with edge labels and a caption defining the legend
5. `section 03 Mockups` — `.mocks` grid of `.mock` blocks, each a `.mock-label` + a faked component rendered in HTML (thread bubbles, sidebar digest rows)
6. `section 04 Key code` — `.code-grid` of two dark code blocks with file-label header (migration SQL, optimistic mutation hook)
7. `section 05 Risks & mitigations` — `.risks` table-like grid (Risk / Sev / Mitigation), severity pills (HIGH/MED/LOW)
8. `section 06 Open questions` — `.q` items with question, discussion, and "Decide with · X, before slice Y" owner line

## Distinctive design moves

- Section headers all use a `<span class="num">01</span>` mono chip beside the serif H2 — consistent enumeration across 6 sections of very different content
- Data-flow SVG uses TWO arrow styles in tandem: solid gray for synchronous request path, dashed clay for the realtime/async fan-out — a single diagram, two semantic channels
- Milestones show progress with a `.dot` (filled if done) plus a vertical `.line` connecting to the next — Gantt-flavored without being a chart
- "Open questions" each name WHO to decide with and BEFORE WHICH SLICE — turns a question into an actionable deadline
- Mockups are real HTML, not screenshots — the reader can resize and play with them inline

## Interactivity (if any)

None — pure CSS + semantic HTML + inline SVG. The plan is meant to be a read-once artifact.

## Pitfalls

- The plan slices must each be independently shippable behind a flag — don't write a waterfall plan disguised as agile.
- Always include risks with severities AND mitigations. Risk-without-mitigation is just complaining.
- The data-flow diagram's two arrow styles must visually agree with the legend caption — don't add a third style.

## Mirrors / siblings

- `01` (code approaches) is upstream: pick the approach, then make THIS plan.
- `17` (PR writeup) is downstream: when the plan ships, here's the writeup.
