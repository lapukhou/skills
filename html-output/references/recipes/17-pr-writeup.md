---
id: 17
slug: pr-writeup
source: 17-pr-writeup.html
title: Author-perspective PR writeup
category: Code Review
density: high
interactivity: light-toggles
triggers: pr writeup, pr description, explain my pr, before after, file by file why, where to focus, test plan, rollout plan, author perspective
---

# Author-perspective PR writeup

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/17-pr-writeup.html`

## When to reach for this

User says something like:
- "Write up PR #312 for my reviewers."
- "Explain the motivation, walk through file by file, tell them where to focus."
- "Draft a PR description with before/after, test plan, rollout."

## Page

- Max-width: 1040px
- Padding: 56px top / 32px sides / 120px bottom
- Body width vibe: main reading column + 200px right-side TOC

## Section order

1. `header.page-head` — mono eyebrow, serif H1 ("#312 — Move notification delivery onto a queue"), `.pr-meta` mono row (files / +adds−dels / branch → main / author), prompt-box quoting the brief
2. `.layout` two-col:
   - `main`:
     - `.tldr` callout — bold "TL;DR" key and a one-paragraph summary
     - `section#why` — H2, lede prose, then `.ba` two-panel Before/After grid with bulleted comparison and a clay-tinted "After" panel
     - `section#tour` — File-by-file. Stack of `<details class="file">` — each summary has chevron + path + badge (new/mod) + +/− stat; body has a "why" paragraph (bold opener) and a dark code snippet showing the relevant diff
     - `section#focus` — "Where to focus your review" — 3 numbered `.item` rows (n + title + description). Item 3 = "What I deliberately did not do"
     - `section#tests` — Test plan: `.test.done` rows with checkmark, label, optional note
     - `section#rollout` — Rollout: timeline of `.step` rows (mono "when" + percentage + description)
   - `nav.toc` (right) — "In this PR" — flat link list with two indent levels for sub-files

## Distinctive design moves

- Bold opener inside each file's "why" prose ("**The heart of the PR.**", "**Where the win shows up.**") — gives the reviewer a one-glance hierarchy across N files
- Before/After comparison uses MEASURED metrics (p99: 1.4s → 180ms), not adjectives — proves the framing
- "Where to focus" explicitly includes "What I deliberately did NOT do" as item 3 — preempts scope-creep review feedback
- Test plan uses task-UI styling (checkbox + label) — feels like a checklist, not a paragraph
- The first two file `<details>` are `open` by default (the most important files); the rest are collapsed — reading order baked into markup

## Interactivity (if any)

Native `<details>` for file expansion. Anchor links in TOC use smooth scroll if enabled. No custom JS required.

## Pitfalls

- Don't order files alphabetically — order by reading priority (the new thing first).
- TL;DR must include the WHY, not just WHAT.
- Always include "deliberately did not do" in focus — bundling unrelated changes is what makes PRs unreviewable.

## Mirrors / siblings

- `03` is the reviewer side of the same PR; this is the author side.
- `16` (implementation plan) is the plan; this is the post-build writeup.
