---
id: 20
slug: editor-prompt-tuner
source: 20-editor-prompt-tuner.html
title: Live prompt template editor with sample fill-in preview
category: Custom Editor
density: high
interactivity: full-app
triggers: prompt tuner, prompt editor, template editor, double brace slots, llm prompt, system prompt, live preview, copy prompt, sample tickets
---

# Live prompt template editor with sample fill-in preview

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/20-editor-prompt-tuner.html`

## When to reach for this

User says something like:
- "Let me edit a system prompt and see it filled with three real samples live."
- "Build a prompt tuner with `{{slot}}` syntax and a copy button."
- "I want to feel how the prompt reads across different customer moods before I ship it."

## Page

- Max-width: 1180px
- Padding: 48px top / 32px sides / 64px bottom
- Body width vibe: two equal panels — editor left, sample previews right

## Section order

1. `header` — mono eyebrow ("Birchline / editor / prompt-tuner"), serif H1 ("Support reply draft prompt"), prose `sub` explaining the workflow ("edit … watch three samples re-render live")
2. `.toolbar` (sticky) — Copy prompt (primary), Reset (ghost), spacer, right-aligned hint "slots use `{{double_brace}}` syntax"
3. `.cols` two-col grid:
   - left `section.panel` — `.ed-toolbar` (Template label + live `#counter` "N chars · ~M tokens"), then a `contenteditable` `.editor` with syntax-highlighted `{{slots}}` (known = oat, unknown = dashed clay warn), then a `.legend` of available-slot chips
   - right `section.panel.preview-panel` — header "Live preview · 3 sample tickets", then `#samples` rendering each of 3 samples with their ticket metadata and the filled template (known slots filled in `.filled` span, unknown slots dashed-clay)
4. `footer` — single mono-flavored line explaining the highlight semantics

## Distinctive design moves

- The editor is a `contenteditable` div with custom syntax highlighting that runs on every `input` event — character offset–based caret save/restore via `TreeWalker` keeps typing smooth
- Three DIFFERENT-mood samples (warm Free user, frustrated Team user, brisk Studio user) are baked in — variety pressure-tests prompt wording across the actual call distribution
- KNOWN slots and UNKNOWN slots are visually distinct in BOTH editor and preview: oat highlight for known, dashed clay underline for unrecognized — typos surface as design errors
- Token counter is approximate (`chars / 4`) but lives next to the editor — the tradeoff between length and cost is visible while editing
- Copy and Reset enter a transient `.copied` / confirmation state when used — the toolbar tells you what just happened

## Interactivity (if any)

Substantial vanilla JS (~250 lines): contenteditable management, custom caret offset save/restore (essential — naive `innerHTML =` blows away the cursor), `{{slot}}` regex highlighter that runs on input, sample fill-in renderer, clipboard copy. No frameworks.

## Pitfalls

- Don't use `innerText` or `contenteditable=plaintext-only` — you need rich highlight spans. But you MUST handle caret restoration, or typing feels broken.
- Always show samples with VARIETY — three friendly tickets won't expose a prompt's failure mode.
- Mark unknown slots prominently. Silent typos in `{{cusomter_name}}` are the bug this editor exists to catch.

## Mirrors / siblings

- `18` (triage board) and `19` (feature flags) are the other editors — different domains, same "edit-and-export" shape.
- `06` (component variants) is a *visual* live editor; this is a *text* live editor with reactive preview.
