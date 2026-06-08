---
name: pp-discovery
description: "Runs the COMPLETE product-discovery flow (JTBD) end-to-end in one go — JTBD Analysis (Job Map + Opportunity Scoring) → App Concept Generation → UX Spec — starting from a use-case.md and producing the job map, opportunity scores, app concepts, and a per-concept UX spec (UX.md), running automatically from stage to stage without stopping for confirmation. Use ONLY when the user wants the whole sequence, not a single step — e.g. 'run discovery on this use case', 'take this use case all the way to app concepts', 'run the full JTBD / discovery pipeline', 'do the complete end-to-end analysis: job map, scoring, concepts, then specs', 'chain all the steps'. Triggers on 'pp-discovery', 'discovery', 'product discovery', 'full / whole JTBD pipeline', 'end-to-end', 'use case to concepts', 'all the steps'. Do NOT use this when the user wants just ONE stage — use the use-case-to-jtbd skill (only the job map + opportunity scores), jtbd-to-concepts (only concepts from existing scores), or concept-to-ux-spec (only a UX spec from an existing concept) instead. This is the JTBD product-discovery flow — NOT a CI/CD build pipeline, a data pipeline, or a generic explainer of the JTBD framework."
---

# Discovery Pipeline (JTBD)

Run the full three-step pipeline that transforms a Use Case Map into mobile app product concepts grounded in ODI opportunity data, then into a build-ready UX spec per concept.

```
use-case.md ──→ job-map.md + opportunity-scores.md ──→ app-concepts-overview.md + concept folders ──→ UX.md per concept
```

## Input

A `use-case.md` file following the Use Case Map format (Problem, Persona, Alternatives, Why, Frequency, Strategic Notes). The user provides the path or the use case is identified from context. If the folder has no `use-case.md`, fall back to the single `*.md` whose frontmatter is tagged `use-case`.

## Output Folder

All generated artifacts go into the same folder as the source `use-case.md`:

```
NNNN-slug/
  use-case.md                  ← input (exists)
  job-map.md                   ← Step 1 output
  opportunity-scores.md        ← Step 1 output
  app-concepts-overview.md     ← Step 2 output (overview, comparison, recommendation)
  <id>-01-<slug>/
    CONCEPT.md                 ← Step 2 output (full concept brief)
    UX.md                      ← Step 3 output (UX spec for this concept)
  <id>-02-<slug>/
    CONCEPT.md                 ← Step 2 output (full concept brief)
    UX.md                      ← Step 3 output (UX spec for this concept)
  <id>-03-<slug>/              ← optional (only if 3 concepts)
    CONCEPT.md                 ← Step 2 output (full concept brief)
    UX.md                      ← Step 3 output (UX spec for this concept)
```

## Execution

Run all three steps sequentially in one pass, advancing automatically from each step to the next without waiting for user confirmation. After each step, print a short progress summary, then continue immediately. Stop only on a hard error (e.g., a required input file is missing). Steps 1–2 run inline in the main pass; Step 3 fans out one subagent per concept.

### Step 1: JTBD Analysis (Job Map + Opportunity Scores)

Read the full SKILL.md at:
```
~/.claude/skills/use-case-to-jtbd/SKILL.md
```

Also read its reference files at `references/odi-framework-reference.md` and `references/scoring-methodology.md` in the same directory.

**Input**: `use-case.md`
**Output**: `job-map.md` and `opportunity-scores.md` in the same folder

Follow the skill's workflow exactly — it runs both phases (ODI job-map decomposition, then opportunity scoring) in one pass and writes both files.

**Progress 1** — After writing `job-map.md` and `opportunity-scores.md`, print a short summary, then continue automatically to Step 2:
- The core functional job statement
- Total desired outcomes generated (with breakdown by step)
- Count of related jobs, emotional jobs, social jobs
- Distribution summary (how many outcomes in each zone)
- Top 3 underserved clusters (name + combined score)
- Recommended growth strategy

### Step 2: App Concept Generation

Read the full SKILL.md at:
```
~/.claude/skills/jtbd-to-concepts/SKILL.md
```

Also read its reference file at `references/concept-design-patterns.md` in the same directory.

**Input**: `use-case.md` + `job-map.md` + `opportunity-scores.md`
**Output**: `app-concepts-overview.md` + `<id>-NN-<slug>/CONCEPT.md` per concept, all in the same folder

Follow the skill's workflow exactly.

**Progress 2** — After writing all concept files, print a short summary, then continue automatically to Step 3:
- Number of concepts generated
- For each concept: name, one-sentence pitch, outcome coverage %, recommended strategy
- List of each concept's `CONCEPT.md` path

### Step 3: UX Spec (per concept, fanned out)

This step turns every concept brief from Step 2 into a build-ready UX spec, using the `concept-to-ux-spec` skill. Its SKILL.md lives at:
```
~/.claude/skills/concept-to-ux-spec/SKILL.md
```

**Input**: each `<id>-NN-<slug>/CONCEPT.md` produced in Step 2
**Output**: `UX.md`, written as a sibling of each `CONCEPT.md` (same concept folder)

Run **one separate subagent per concept**, in parallel — launch them in a single message with multiple Agent tool calls. Each subagent handles exactly one concept and is fully independent of the others. Give each subagent a prompt along these lines:

> Read and follow `~/.claude/skills/concept-to-ux-spec/SKILL.md` exactly. Your input concept is at `<absolute path to that concept's CONCEPT.md>`. Write the resulting UX spec to `UX.md` as a sibling of that CONCEPT.md (i.e. inside the same concept folder). Produce only `UX.md` — no other files. When done, report the path you wrote and a one-line summary of the spec.

Do not write any `UX.md` yourself in the main pass — delegate each one to its own subagent so the concepts are spec'd concurrently and in isolation.

**Final Summary** — After all subagents finish, present to the user:
- Number of concepts generated and number of UX specs written
- For each concept: name, one-sentence pitch, outcome coverage %, recommended strategy, and its `UX.md` path
- Which concept is recommended to pursue first and why
- List of all generated files with paths (overview + each concept folder's `CONCEPT.md` and `UX.md`)
- **Suggested next step**: pick one concept and run the `ios-design-md` skill to establish its design system — feed that concept's `UX.md` Surface plane (Visual Tone, iOS Platform Conventions, Motion & Feedback) and Emotional Design Direction as the brand/brief. `ios-design-md` is run once for the chosen concept, not per concept.

## Partial Runs

The user may request only part of the pipeline:
- "Just the JTBD analysis" / "job map and scoring" → Run Step 1 only, stop after Progress 1
- "Generate concepts" → Verify both `job-map.md` and `opportunity-scores.md` exist, run Step 2 only (stop after Progress 2)
- "Write the UX specs" / "spec out the concepts" → Verify concept folders with `CONCEPT.md` exist, run Step 3 only
- "Continue from step 2" → Verify `job-map.md` and `opportunity-scores.md` exist, run Steps 2-3

If a required input file is missing, tell the user which file is needed and which step produces it.

## Resuming After Changes

If the user modifies an intermediate artifact (e.g., edits `job-map.md` to change the core job), downstream artifacts become stale. When resuming:
- Check file modification timestamps
- If an input was modified after its downstream output was created, warn the user and suggest regenerating

## Language

All artifacts and checkpoint summaries in English, regardless of the user's language.
