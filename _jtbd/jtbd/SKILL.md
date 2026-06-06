---
name: jtbd
description: "Runs the COMPLETE three-stage JTBD flow end-to-end in one go — Job Map → Opportunity Scoring → App Concept Generation — starting from a use-case.md and producing the job map, opportunity scores, and app concepts, running automatically from stage to stage without stopping for confirmation. Use ONLY when the user wants the whole sequence or all three stages, not a single step — e.g. 'take this use case all the way to app concepts', 'run the full JTBD pipeline', 'do the complete end-to-end analysis: job map, scoring, then concepts', 'chain all three steps'. Triggers on 'full / whole JTBD pipeline', 'end-to-end', 'use case to concepts', 'all three steps'. Do NOT use this when the user wants just ONE stage — use the jtbd-job-map skill (only the job map), jtbd-opportunity-scoring (only scoring an existing job map), or jtbd-app-concepts (only concepts from existing scores) instead. This is the JTBD product-analysis flow — NOT a CI/CD build pipeline, a data pipeline, or a generic explainer of the JTBD framework."
---

# JTBD Pipeline

Run the full three-step pipeline that transforms a Use Case Map into mobile app product concepts grounded in ODI opportunity data.

```
use-case.md ──→ job-map.md ──→ opportunity-scores.md ──→ app-concepts-overview.md + concept folders
```

## Input

A `use-case.md` file following the Use Case Map format (Problem, Persona, Alternatives, Why, Frequency, Strategic Notes). The user provides the path or the use case is identified from context.

## Output Folder

All generated artifacts go into the same folder as the source `use-case.md`:

```
NNNN-slug/
  use-case.md                  ← input (exists)
  job-map.md                   ← Step 1 output
  opportunity-scores.md        ← Step 2 output
  app-concepts-overview.md     ← Step 3 output (overview, comparison, recommendation)
  <id>-01-<slug>/
    concept.md                 ← Step 3 output (full concept brief)
  <id>-02-<slug>/
    concept.md                 ← Step 3 output (full concept brief)
  <id>-03-<slug>/              ← optional (only if 3 concepts)
    concept.md                 ← Step 3 output (full concept brief)
```

## Execution

Run all three steps sequentially in one pass, advancing automatically from each step to the next without waiting for user confirmation. After each step, print a short progress summary, then continue immediately. Stop only on a hard error (e.g., a required input file is missing).

### Step 1: Job Map

Read the full SKILL.md at:
```
~/.claude/skills/jtbd-job-map/SKILL.md
```

Also read its reference file at `references/odi-framework-reference.md` in the same directory.

**Input**: `use-case.md`
**Output**: `job-map.md` in the same folder

Follow the skill's workflow exactly.

**Progress 1** — After writing `job-map.md`, print a short summary, then continue automatically to Step 2:
- The core functional job statement
- Total desired outcomes generated (with breakdown by step)
- Count of related jobs, emotional jobs, social jobs

### Step 2: Opportunity Scoring

Read the full SKILL.md at:
```
~/.claude/skills/jtbd-opportunity-scoring/SKILL.md
```

Also read its reference file at `references/scoring-methodology.md` in the same directory.

**Input**: `use-case.md` + `job-map.md`
**Output**: `opportunity-scores.md` in the same folder

Follow the skill's workflow exactly.

**Progress 2** — After writing `opportunity-scores.md`, print a short summary, then continue automatically to Step 3:
- Distribution summary (how many outcomes in each zone)
- Top 3 underserved clusters (name + combined score)
- Recommended growth strategy

### Step 3: App Concept Generation

Read the full SKILL.md at:
```
~/.claude/skills/jtbd-app-concepts/SKILL.md
```

Also read its reference file at `references/concept-design-patterns.md` in the same directory.

**Input**: `use-case.md` + `job-map.md` + `opportunity-scores.md`
**Output**: `app-concepts-overview.md` + `concept-<N>-<slug>/concept.md` per concept, all in the same folder

Follow the skill's workflow exactly.

**Final Summary** — After writing all concept files, present to the user:
- Number of concepts generated
- For each concept: name, one-sentence pitch, outcome coverage %, recommended strategy
- Which concept is recommended to pursue first and why
- List of all generated files with paths (overview + each concept folder)

## Partial Runs

The user may request only part of the pipeline:
- "Just the job map" → Run Step 1 only, stop after Progress 1
- "Score the opportunities" → Verify `job-map.md` exists, run Step 2 only
- "Generate concepts" → Verify both `job-map.md` and `opportunity-scores.md` exist, run Step 3 only
- "Continue from step 2" → Verify `job-map.md` exists, run Steps 2-3

If a required input file is missing, tell the user which file is needed and which step produces it.

## Resuming After Changes

If the user modifies an intermediate artifact (e.g., edits `job-map.md` to change the core job), downstream artifacts become stale. When resuming:
- Check file modification timestamps
- If an input was modified after its downstream output was created, warn the user and suggest regenerating

## Language

All artifacts and checkpoint summaries in English, regardless of the user's language.
