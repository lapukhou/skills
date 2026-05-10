---
id: 12
slug: incident-report
source: 12-incident-report.html
title: Incident post-mortem report
category: Reports
density: high
interactivity: none
triggers: incident report, post mortem, postmortem, sev-2, root cause, timeline, action items, outage report, 502s, what happened
---

# Incident post-mortem report

**Source file** — `/Users/lapukhou_icloud/.claude/skills/html-output/sources/12-incident-report.html`

## When to reach for this

User says something like:
- "Write up the post-mortem for INC-2025-0412."
- "Draft an incident report with timeline, root cause, impact, action items."
- "Summarize what happened during the 502 spike on Tuesday."

## Page

- Max-width: 820px
- Padding: 56px top / 24px sides / 120px bottom
- Body width vibe: single-column read-it-once report

## Section order

1. `header` — mono `inc-id` ("INC-2025-0412"), serif H1, meta-row of pills (SEV-2 / Resolved / Duration 47m / Detected ... / Owner ...)
2. `.tldr` — clay-tinted callout box with bold "TL;DR" label and one-paragraph summary
3. `section#timeline` — H2 + `hr.rule`, vertical `.timeline` of `.tl-entry` rows (dot, mono time, prose body). Impact and Mitigated entries use `.tl-dot.impact` and `.tl-dot.mitigated` modifiers
4. `section#root-cause` — H2 + rule, two prose paragraphs explaining what + why + what slowed diagnosis, followed by a `.code-panel` showing the offending YAML diff
5. `section#impact` — H2 + rule, `<table class="impact">` of label/value rows (requests failed, peak error rate, users affected, data loss, SLA)
6. `section#actions` — H2 + rule, list of `.ai-row` items (checkbox, monogram avatar, description, due date). Done items get `.done` strikethrough
7. `footer` — authoring/review credits

## Distinctive design moves

- The TL;DR sits OUTSIDE the timeline so a busy executive gets the whole story in 4 lines without scrolling
- Timeline dots come in three flavors (default / impact-clay / mitigated-olive) — visual scan tells you "when did it start hurting / when did it stop"
- Root-cause section pairs prose with the literal diff that broke things — code-panel uses `.diff-line.add/del/ctx` styling
- Action items mimic the team's task UI (avatar + checkbox + due date) — feels portable to a ticket tracker
- Pill row in the header packs severity, status, and 3 key facts before the first paragraph

## Interactivity (if any)

None — pure CSS + semantic HTML. Smooth scroll behavior on the html root for anchor jumps from section IDs.

## Pitfalls

- The timeline is not a duration plot — it's a sequence. Don't try to scale gaps to wall-clock time.
- Include "what slowed diagnosis" in root cause. Blameless and useful.
- Every action item gets an owner. No `TBD` avatars — that's a smell.

## Mirrors / siblings

- `11` (status-report) is the proactive weekly; this is the reactive post-event.
