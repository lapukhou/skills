---
name: pp-discovery
description: "Runs the COMPLETE product-discovery flow (JTBD) end-to-end in one go — JTBD Analysis (Job Map + Opportunity Scoring) → Concept Sketches + Winner Selection (DECISION.md + CONCEPT.md) → UX Spec for the winner — starting from a use-case.md, running automatically from stage to stage without stopping for confirmation. Each stage runs in its own subagent; the orchestrator verifies scoring arithmetic and cross-artifact outcome-ID consistency between stages. Use ONLY when the user wants the whole sequence, not a single step — e.g. 'run discovery on this use case', 'take this use case all the way to an app concept', 'run the full JTBD / discovery pipeline', 'do the complete end-to-end analysis: job map, scoring, concepts, then spec', 'chain all the steps'. Triggers on 'pp-discovery', 'discovery', 'product discovery', 'full / whole JTBD pipeline', 'end-to-end', 'use case to concepts', 'all the steps'. Do NOT use this when the user wants just ONE stage — use the use-case-to-jtbd skill (only the job map + opportunity scores), jtbd-to-concepts (only concept sketches / expanding a sketch from existing scores), or concept-to-ux-spec (only a UX spec from an existing concept) instead. This is the JTBD product-discovery flow — NOT a CI/CD build pipeline, a data pipeline, or a generic explainer of the JTBD framework."
---

# Discovery Pipeline (JTBD)

Run the full three-stage pipeline that transforms a Use Case Map into an ODI-grounded app concept and a build-ready UX spec:

```
use-case.md ──→ job-map.md + opportunity-scores.md ──→ DECISION.md (sketches + winner) + CONCEPT.md ──→ UX.md
```

## Resolving the stage skills

Each stage follows the SKILL.md of an existing skill. Resolve each skill directory in this order:

1. `<project root>/.claude/skills/<skill-name>/` — the project root is the repository containing the use case folders
2. `~/.claude/skills/<skill-name>/` — fallback only if the project copy does not exist

Verify the SKILL.md path exists before passing it to a subagent. If neither location has it, stop and tell the user which skill is missing.

## Input

A `use-case.md` file following the Use Case Map format (Problem, Persona, Alternatives, Why, Frequency, Strategic Notes). The user provides the path or the use case is identified from context. If the folder has no `use-case.md`, fall back to the single `*.md` whose frontmatter is tagged `use-case`.

## Output artifacts

All artifacts go into the folder of the source `use-case.md`:

| Stage | Artifacts |
|-------|-----------|
| 1 | `job-map.md`, `opportunity-scores.md` |
| 2 | `DECISION.md` (sketches, comparison, recommendation, decision), `<id>-NN-<slug>/CONCEPT.md` (winner only) |
| 3 | `<id>-NN-<slug>/UX.md` (sibling of the winner's CONCEPT.md) |

The detailed folder structure and file templates are owned by the stage skills (see `jtbd-to-concepts` for the concept folder layout) — do not restate them here or in prompts; the subagents read them from the SKILL.md files.

## Execution

Run the three stages sequentially in one pass, advancing automatically without waiting for user confirmation. **Each stage runs in its own subagent** so every stage gets a fresh context and the orchestrator stays light; artifacts are exchanged through files. After each stage, relay the subagent's summary to the user as a short progress note, run the inter-stage verification, then continue immediately. Stop only on a hard error (a required input file is missing, or a subagent reports it could not complete).

Every subagent prompt must include this standing instruction:

> Run unattended: never ask the user questions. When the skill says to ask, make the most reasonable assumption instead and record it in the artifact (in `Confidence & Limitations`, `Open Questions`, or an `Assumption:` line — whichever the skill's format provides).

### Stage 1: JTBD Analysis (Job Map + Opportunity Scores)

Launch one subagent with a prompt along these lines:

> Read and follow `<resolved path>/use-case-to-jtbd/SKILL.md` exactly, including its reference files `references/odi-framework-reference.md` and `references/scoring-methodology.md`. Your input use case is at `<absolute path to use-case.md>`. Write `job-map.md` and `opportunity-scores.md` into the same folder, including the `source_hashes` frontmatter the skill specifies. Do not run the optional market reality check. [standing unattended instruction] When done, report: the core functional job statement; outcome counts (job map total by step, consumption chain total); counts of related / emotional / social jobs; the zone distribution; the top 3 underserved clusters with combined scores; and the recommended growth strategy.

**Progress 1** — relay the subagent's summary, then verify before continuing.

### Stage 1 verification: scoring arithmetic

The opportunity tables contain 40-80+ rows of `Score = Imp + max(Imp − Sat, 0)` plus zone thresholds — exactly the kind of arithmetic that drifts. Verify mechanically, in the orchestrator:

```bash
python3 - "<path to opportunity-scores.md>" <<'EOF'
import re, sys
zones = lambda s, imp, sat: ("Extreme" if s >= 15 else "High" if s >= 12 else "Moderate" if s >= 10 else "Overserved" if sat - imp >= 3 else "Table Stakes" if imp >= 7 and sat >= 7 else "Appropriately Served")
errs = 0
for line in open(sys.argv[1]):
    m = re.match(r'^\|\s*([A-Z]+-\d+)\s*\|.*?\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|\s*([^|]+)\|', line)
    if not m: continue
    oid, imp, sat, score, zone = m.group(1), int(m.group(2)), int(m.group(3)), float(m.group(4)), m.group(5).strip()
    want = imp + max(imp - sat, 0)
    if abs(score - want) > 0.01:
        print(f"{oid}: score {score} should be {want}"); errs += 1
    zw = zones(want, imp, sat)
    if zw.lower().split()[0] not in zone.lower():
        print(f"{oid}: zone '{zone}' should be {zw}"); errs += 1
print(f"{errs} discrepancies")
EOF
```

Adapt the regex if the table layout differs. For every discrepancy: fix the Score/Zone cell in `opportunity-scores.md` with Edit, then re-run until clean. If fixes changed which outcomes are underserved, also correct the affected landscape tables and cluster sums before proceeding.

### Stage 2: Concept Sketches → Winner Concept

Launch one subagent with a prompt along these lines:

> Read and follow `<resolved path>/jtbd-to-concepts/SKILL.md` exactly, including its reference files `references/concept-design-patterns.md` and `references/octalysis-motivation-reference.md`. Run in **unattended mode** as the skill defines it (auto-select the recommended sketch; record that the selection was automatic). Your inputs are `<absolute paths to use-case.md, job-map.md, opportunity-scores.md>`. Write `DECISION.md` and the winner's `<id>-NN-<slug>/CONCEPT.md` per the skill. [standing unattended instruction] When done, report: each sketch's name and one-sentence pitch; which sketch won and the recommendation reasoning in 2-3 sentences; and the absolute path to the winner's CONCEPT.md.

**Progress 2** — relay the subagent's summary (all sketches + winner + why), then continue.

### Stage 3: UX Spec (winner)

Launch one subagent with a prompt along these lines:

> Read and follow `<resolved path>/concept-to-ux-spec/SKILL.md` exactly, in its unattended mode. Your input concept is at `<absolute path to the winner's CONCEPT.md>`. Write the resulting UX spec to `UX.md` as a sibling of that CONCEPT.md. Produce only `UX.md` — no other files. [standing unattended instruction] When done, report the path you wrote and a one-line summary of the spec.

If the user explicitly asked to expand and spec **multiple** sketches, run Stage 2's "expand sketch N" partial for each extra sketch first, then launch the Stage 3 subagents for all concepts in parallel (one Agent call per concept, in a single message).

### Stage 4: Consistency check + Final Summary

**Outcome-ID consistency check** (orchestrator, mechanical): collect every outcome ID referenced in the winner's `CONCEPT.md` and `UX.md` (`grep -oE '\b[A-Z]{2,5}-[0-9]+\b' | sort -u`) and verify each exists in `opportunity-scores.md`. Report any dangling IDs and fix them (or have a quick subagent fix them) before declaring success — traceability is the pipeline's core promise.

**Final summary** — present to the user:
- The core job, outcome counts, and recommended growth strategy (from Stage 1)
- All sketches (name + pitch) and which one won, with the reasoning
- All generated files with paths: `job-map.md`, `opportunity-scores.md`, `DECISION.md`, winner's `CONCEPT.md` and `UX.md`
- A reminder that the other sketches live in `DECISION.md` and can be expanded later with "expand sketch N"
- **Suggested next step**: run the `ios-design-md` skill for the winning concept to establish its design system — feed the `UX.md` Surface plane (Visual Tone, System Integration, Copy Voice, Motion & Feedback) and the concept's Emotional Design Direction as the brand/brief. The UX spec is platform-agnostic ("mobile" only); `ios-design-md` is where the platform and all technology choices enter. It runs once for the chosen concept.

## Partial Runs

The user may request only part of the pipeline:
- "Just the JTBD analysis" / "job map and scoring" → Stage 1 + its verification only
- "Generate concepts" → verify `job-map.md` and `opportunity-scores.md` exist, run Stage 2 only
- "Expand sketch N" → verify `DECISION.md` exists, run the jtbd-to-concepts "expand sketch N" partial in a subagent, then offer Stage 3 for it
- "Write the UX spec" / "spec out the concept" → verify the concept folder with `CONCEPT.md` exists, run Stage 3 only
- "Continue from concepts" → verify Stage 1 artifacts exist, run Stages 2-3

If a required input file is missing, tell the user which file is needed and which stage produces it.

## Staleness (resuming after changes)

Generated artifacts carry `source_hashes` in their frontmatter (short hashes of their inputs, `shasum -a 256 <file> | cut -c1-12`). Before any partial run or resume, recompute the hashes of the inputs and compare with the recorded values. On mismatch, warn the user that the downstream artifact is stale (its input changed since generation) and suggest regenerating from the earliest stale stage. Do not silently build on stale inputs.

## Language

All artifacts and progress summaries in English, regardless of the user's language.
