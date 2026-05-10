---
id: 03
slug: code-review-pr
source: 03-code-review-pr.html
title: PR review summary with annotated diffs
category: Code Review
density: high
interactivity: none
triggers: pr review, code review, review summary, diff annotations, file by file review, blocking nit, risk map, github pr writeup, review comments
---

# PR review summary with annotated diffs

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/03-code-review-pr.html`

## When to reach for this

User says something like:
- "Review PR #247 and give me a writeup with file-by-file findings."
- "Annotate the diff with blocking issues and nits."
- "Summarize this PR like a thorough code reviewer would."

## Page

- Max-width: 920px
- Padding: 48px top / 24px sides / 80px bottom
- Body width vibe: prose-led, single column reading

## Section order

1. `header.pr-head` — repo line, serif H1, meta row (avatar+author, branch chip, +adds/−dels stat)
2. `section.prose` — "What this PR does" bulleted summary
3. `section` — "Risk map": clickable chips per file, color-coded (safe/medium/attention), with a legend underneath linking down to file cards
4. `section` — "Files": stack of `.file-card` articles, each with file-path header, risk tag, +/− delta, annotated `.diff` (line numbers, add/del/ctx/hunk rows), and `.comments` bubbles ("Blocking", "Nit") anchored to a line number
5. `details.file-collapsed` items — safe/trivial files folded behind a one-line summary
6. `footer.next-steps` — recommended actions / approval path

## Distinctive design moves

- Risk-map jump chips at the top use color (olive/oat/clay) AND anchor links — they double as a table of contents
- Diff rendered as semantic HTML rows, not `<pre>`, with three-column grid (line# / +-/space marker / code). Adds get olive tint, deletes rust tint
- Comment bubbles anchored to a specific line via mono `.anchor` ("line 11") above each bubble, with a `Blocking` or `Nit` inline label
- Avatar is monogram initials in an oat-filled 36px circle — no real images
- Safe files collapse into `<details>` so the page emphasizes only what needs review attention

## Interactivity (if any)

None — pure CSS + semantic HTML. Native `<details>` for collapsed files, plain anchor links for risk-map navigation.

## Pitfalls

- Don't make every file a full diff card; collapse anything `safe` into `<details>`.
- The risk-map chip colors must match the per-file `.risk-tag` colors — they're one system.
- Use `Blocking` (clay) sparingly; if everything is blocking, nothing is.

## Mirrors / siblings

- `17` (PR writeup) is the *author* perspective on the same PR; this is the *reviewer* perspective.
- `04` (code understanding) explains code without judgement; this judges code with diffs.
