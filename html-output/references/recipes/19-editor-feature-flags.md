---
id: 19
slug: editor-feature-flags
source: 19-editor-feature-flags.html
title: Feature-flag config editor with dependency warnings and diff export
category: Custom Editor
density: high
interactivity: full-app
triggers: feature flags, flag editor, toggle flags, flags.json, copy diff, dependency warning, rollout percent, prerequisite flag, json editor
---

# Feature-flag config editor with dependency warnings and diff export

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/19-editor-feature-flags.html`

## When to reach for this

User says something like:
- "Build me a form editor for our flags.production.json."
- "Toggle flags, warn me if a dependency is off, give me a copyable diff."
- "I want to see only the lines that changed so I can paste them into the file."

## Page

- Max-width: 1080px
- Padding: 48px top / 32px sides / 64px bottom
- Body width vibe: main form column + 320px sticky sidebar

## Section order

1. `header` — mono eyebrow ("Birchline / editor / feature-flags"), serif H1 set to the filename (`flags.production.json`), prose `sub` explaining the goal
2. `.layout` two-col grid:
   - top spans both: `.banner` (hidden by default) — appears only when a prerequisite-violating flag is on, warns "N flag is enabled without its prerequisite"
   - left `.form-col` — `<section class="group">` per category (Onboarding, Sync engine, Billing, Internal). Each group has a head (name + meta count) and a list of `.flag` rows: toggle switch + key + optional rollout `%` badge + description + optional `requires X` chip
   - right `aside.sidebar` (sticky) — "Pending changes" label + count, then a `<pre class="diff">` showing the JSON `-old / +new` diff, then a stack of buttons: Copy diff (primary, disabled when empty), Copy full JSON, Reset

## Distinctive design moves

- Live JSON-style `-/+` diff in the sidebar updates on every toggle — you SEE the patch you're about to paste before you paste it
- A `requires` chip on a flag row shows a warning glyph and the prerequisite name; toggling on a flag with an off prereq surfaces the global yellow banner above the form
- Rollout percentage flags get an inline `25%` mono badge in clay — not a separate row, you scan them at a glance among on/off flags
- "Copy diff" is the primary action, NOT "Copy full JSON" — the workflow is "patch the file, don't replace it"
- Initial state is frozen in `INITIAL = {...}` at load — Reset reverts to that snapshot

## Interactivity (if any)

~150 lines of vanilla JS: build form from a `GROUPS` data structure, `currentState()` reads all checkboxes, `computeDiff()` compares to `INITIAL`, banner shown when any `requires` is violated, clipboard buttons via `navigator.clipboard`. Each button enters a transient `.copied` state.

## Pitfalls

- Don't show the diff as a single JSON blob — the `-old / +new` line pairing is what makes it reviewable.
- Banner must update reactively — stale "1 violation" warnings make the editor useless.
- Group flags by purpose, not alphabetically. Onboarding/Sync/Billing/Internal is meaningful; alphabetical isn't.

## Mirrors / siblings

- `18` (triage board) is the other dense editor; this is form-based, that one is drag-based.
- `20` (prompt tuner) is the third editor — same export-friendly pattern, different domain.
