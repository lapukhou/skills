---
name: jtbd-to-concepts
description: "Generates mobile app product concepts from an EXISTING set of prioritized ODI opportunity scores in two phases — first 2-3 short concept SKETCHES with a comparison and recommendation (written to DECISION.md), then ONE full concept brief (CONCEPT.md) for the selected winner, traced back to the underserved outcomes with a core loop and screen-level descriptions. This is the concept-generation stage of the JTBD flow (after use-case-to-jtbd): input is opportunity-scores.md, output is DECISION.md + the winner's CONCEPT.md. Use when the user has scored opportunities or underserved outcomes and wants to turn them into concrete app concepts grounded in that JTBD data — e.g. 'generate concepts from opportunity-scores.md', 'turn these underserved outcomes into product concepts', 'concept briefs with outcome traceability', 'ideate app solutions from the opportunity landscape', 'expand sketch 2 into a full concept'. Triggers on 'app concept', 'concept sketch', 'concept brief', 'product concept from outcomes', 'ideate from the opportunity scores', 'expand sketch'. Do NOT use this when there are no opportunity scores yet: decomposing and scoring a use case (job map + opportunity scores) is the use-case-to-jtbd skill, and running the full discovery pipeline end-to-end is pp-discovery. For a raw, un-analyzed app idea (persona / alternative / problem) use use-case; for writing a UX spec use concept-to-ux-spec."
---

# Mobile App Concept Generator

Generate mobile app product concepts grounded in prioritized ODI opportunity data, in two phases:

1. **Sketch phase** — 2-3 short concept sketches representing different strategic bets, plus a comparison and a recommendation. All of this goes into one decision-memo artifact: `DECISION.md`.
2. **Expansion phase** — the selected winner (and only the winner) is expanded into a full concept brief: `CONCEPT.md` in its own folder.

This keeps the divergent exploration cheap (sketches) and spends the full effort (screens, retention audit) only on the concept that will actually move forward. Non-winning sketches stay in `DECISION.md` and can be expanded later on request.

## Position in the Pipeline

```
Use Case → Job Map → Opportunity Scores → **Concept Sketches → Winner Concept** (this skill) → UX Spec
```

This is the creative leap — moving from "what's unmet" to "what could we build." The preceding skills ensured rigor in problem definition and prioritization. This skill channels that rigor into solution design so that every concept is justified by outcome data, not wishful thinking.

## Core Principle: Outcome-Traced Ideation

Every feature, screen, and interaction in a concept must trace back to one or more desired outcomes from the opportunity scores. If a feature cannot be linked to an underserved or table-stakes outcome, it does not belong in the concept.

This is **not** traditional brainstorming. The constraint is the value:
- Traditional: "What cool features could this app have?" → divergent, ungrounded
- Outcome-traced: "What mechanism could minimize the time it takes to [top underserved outcome]?" → convergent, grounded

## Input

Three documents:
1. **opportunity-scores.md** — output of the use-case-to-jtbd skill (scored outcomes, clusters, growth strategy recommendation, opportunity brief)
2. **job-map.md** — output of the use-case-to-jtbd skill (core job, job map steps, related jobs, emotional/social jobs)
3. **use-case.md** — the original Use Case Map (Problem, Persona, Alternatives, Why, Frequency, Strategic Notes)

Read all three files completely before starting.

## Modes

- **Interactive (default)**: after writing the sketches, comparison, and recommendation, pause and ask the user which sketch to expand (present the options with the recommendation marked). Expand the chosen one.
- **Unattended** (running inside pp-discovery, as a subagent, or when the user said to run without confirmation): never ask. Auto-select the recommended sketch, record in `DECISION.md` that the selection was automatic, and proceed to expansion.

In both modes, never ask the user clarifying questions mid-analysis — make the most reasonable assumption and record it in the relevant section.

## Concept count

Default: 2-3 sketches (3 when the opportunity landscape has 3+ distinct clusters, otherwise 2). If the user asks for a specific number (e.g., "give me 4 concepts", "just one concept"), honor it. With "just one concept", still write `DECISION.md` (one sketch, no comparison table, a short rationale instead) so downstream artifacts have a stable parent.

## Language

Conduct the entire workflow and produce all artifacts in English, regardless of the language the user writes in.

## Workflow

### Step 1: Extract the Design Inputs

From the three source documents, compile:

1. **Top opportunity clusters** — from opportunity-scores.md, the 2-4 highest-scoring underserved clusters
2. **Table stakes** — outcomes that must be addressed for credibility (high importance, high satisfaction — users expect these)
3. **Overserved outcomes** — outcomes to deliberately skip or simplify (do not over-invest here)
4. **Growth strategy** — the recommended strategy from the opportunity brief (differentiated, dominant, or disruptive)
5. **Emotional/social jobs** — from job-map.md, the feelings and perceptions the user cares about (these shape tone, copy, and visual design — not features)
6. **Related jobs** — from job-map.md, adjacent jobs that could expand scope
7. **Persona constraints** — from use-case.md, practical constraints on the solution (device usage patterns, time windows, competing apps, motivation triggers)
8. **Anti-patterns from alternatives** — from use-case.md, what existing alternatives get wrong (the product must avoid these failure modes)
9. **Frequency** — from use-case.md, how often the job occurs. This determines the core loop model (see Step 5).

### Step 2: Generate Solution Mechanisms

For each top opportunity cluster, brainstorm 3-5 **solution mechanisms** — specific ways a mobile app could address the cluster's underserved outcomes.

**Solution mechanism format:**
```
Mechanism: [2-4 word name]
Addresses: [list of outcome IDs from the cluster]
How it works: [2-3 sentences describing the mechanism in behavioral terms — what the user does, what the app does, what changes]
Outcome coverage: [N of M outcomes in the cluster]
```

**Rules for generating mechanisms:**
- Each mechanism must address at least 2 outcomes from the cluster
- Describe in behavioral terms (what happens), not technical terms (how it's built)
- Consider the persona's constraints — a mechanism that demands high activation energy at the persona's moment of use will fail (e.g., anything effortful at bedtime for a wind-down persona, anything requiring two hands mid-workout)
- Check against alternative anti-patterns — if the use case shows that willpower-based approaches fail for this persona, a mechanism that relies on willpower is not a mechanism
- Prefer mechanisms that create positive feedback loops over one-time interventions
- Consider how the mechanism interacts with the phone's existing capabilities (notifications, screen state, sensors, system APIs)

### Step 3: Sketch the Concepts

Combine mechanisms into 2-3 distinct **concept sketches**. Each sketch is a compact (~25-35 line) summary of a coherent app vision — enough to compare and choose, not a full brief.

**How to differentiate concepts:**

The sketches should represent meaningfully different strategic bets, not minor variations. Differentiate along one or more of these axes:

| Axis | Example variation |
|------|-------------------|
| **Strategy** | Concept A = differentiated (premium, full-featured); Concept B = disruptive (free, focused) |
| **Job scope** | Concept A = core job only; Concept B = core job + 2-3 related jobs (platform play) |
| **Intervention model** | Concept A = proactive (app initiates); Concept B = reactive (user initiates) |
| **Behavioral approach** | Concept A = friction-based (makes the undesired default harder); Concept B = reward-based (makes the desired behavior more appealing) |
| **Depth vs breadth** | Concept A = deep on one cluster; Concept B = moderate across multiple clusters |

**Each sketch contains (and nothing more):**

1. **Name** — a working title (descriptive label, not a brand name or pun)
2. **Pitch** — one sentence: what it does, for whom, why it's different from alternatives
3. **Strategy** — which growth strategy it embodies, one line of why
4. **Clusters & key outcomes** — which clusters it targets, with the 5-8 highest-scoring outcome IDs it addresses
5. **Core mechanisms** — 2-4 mechanism names from Step 2 (one line each, referencing the Solution Mechanisms section)
6. **Core loop (compact)** — the loop in 4 arrow-separated phrases (full mapping happens only for the winner)
7. **Differentiation** — which axis separates it from the other sketches, one line
8. **Key risks** — the 1-2 dominant risks (adoption / retention / execution / market), one line each

### Step 4: Compare and Recommend

Write a single comparison table plus a recommendation. Keep it tight — this is a decision memo, not a report.

**Comparison table columns:** Strategy | Clusters covered (n of N) | Underserved outcomes addressed (n of total) | Table stakes covered | Dominant risk | Frequency fit.

**Recommendation:** name the sketch to pursue first and justify it in 3-5 sentences, referencing outcome coverage, risk profile, fit with the recommended growth strategy, and persona constraints. If a sensible sequence exists ("start with A, evolve toward B"), state it in one sentence.

Write `DECISION.md` now (see Output Format) — sketches, comparison, recommendation, with the Decision section still pending.

### Step 5: Select the Winner

- **Interactive mode**: ask the user which sketch to expand, presenting each sketch's name + pitch and marking the recommended one. Honor their choice.
- **Unattended mode**: select the recommended sketch automatically.

Record the result in the `Decision` section of `DECISION.md`: which concept, and whether it was selected by the user or auto-selected by recommendation.

### Step 6: Expand the Winner into CONCEPT.md

Create the winner's folder and full brief: `<id>-NN-<slug>/CONCEPT.md` (NN = the sketch's number, e.g. `0033-02-studio-shared-library`). Expand only the winner.

#### 6a. Core Loop

Pick the loop model based on the use case's **Frequency**:

| Frequency | Loop model | Phases |
|-----------|-----------|--------|
| Daily / several times a week | **Habit loop** (Hook) | Trigger → Action → Variable Reward → Investment |
| Weekly to monthly | **Re-engagement loop** | Re-entry Trigger → Session Value → Durable Artifact → Return Reason |
| Episodic / rare (quarterly, seasonal, life-event) | **Job-completion loop** | Entry → Guided Progress → Completion → Residue (saved state that makes the next episode easier) |

**Rules (all models):**
- The trigger must fit the persona's context from the use case (time, place, device state, emotional state)
- The core action must be lower-friction than the competing default behavior named in the use case's Alternatives
- The reward / session value must address an emotional job from the job map
- The investment / artifact / residue should create personalization or accumulated value that raises switching cost

Map each loop phase to specific desired outcome IDs.

#### 6b. Key Screens

Describe 5-8 key screens that represent the essential user journey.

**Screen description format:**
```
Screen: [Name]
Purpose: [What job map step(s) this screen serves]
Outcomes addressed: [IDs of desired outcomes this screen helps achieve]
What the user sees: [2-4 sentences describing the visual content and layout]
What the user does: [1-2 sentences describing the interaction]
What happens next: [Where the user goes after this screen]
```

**Rules:**
- Every screen must trace to at least one desired outcome
- Screens must cover the full core loop (each loop phase has a home somewhere)
- Include the first-time experience (onboarding) — this addresses consumption chain outcomes
- Include the recurring-use experience at the job's natural frequency
- Include at least one feedback/progress screen (addresses Monitor and Conclude steps)
- Describe content and interactions, not pixel-level visual design
- Match the persona's usage context (e.g., screens used at night should be dark and low-stimulation; screens used on the go should be glanceable and one-handed)

#### 6c. Retention Audit

The ODI core of the pipeline answers "what to build"; this audit answers "will anyone still be using it in week three." Answer five questions, each in 1-3 sentences grounded in the concept's actual mechanisms and screens (name them). Use the Octalysis Core Drives (see `references/octalysis-motivation-reference.md`) as **vocabulary** — name the drives at work where it sharpens the answer — but do not score them numerically: numeric motivation scores for a paper concept are false precision.

1. **Return reason** — after the novelty of the first week wears off, what concretely brings the user back? Name the mechanism or screen and the moment it fires.
2. **Intrinsic vs extrinsic** — does ongoing motivation come from the experience itself (creativity, social connection, curiosity — CD3/CD5/CD7) or from external rewards (streaks, points, loss-avoidance — CD2/CD4/CD6/CD8)? Extrinsic-dominant designs plateau; state which dominates here and why that is acceptable for this strategy, or not.
3. **Black-hat risk** — do any mechanisms lean on loss, scarcity, or FOMO (CD6/CD8)? If yes, what keeps their use surgical rather than structural, and where is the burnout/resentment boundary?
4. **Evergreen novelty** — does the user's own activity generate novelty, or does retention depend on a content pipeline? If the latter, flag the operational cost honestly.
5. **Weakest link** — the single most likely retention failure mode for this persona at this frequency, one line.

If a question exposes a real gap, recommend at most one mechanism adjustment, traced to an existing underserved outcome — no ungrounded gamification.

#### 6d. Anti-scope

List what this concept deliberately does NOT do, grounded in overserved outcomes and anti-use-cases from the use case.

## Output Format

### File Structure

```
<root folder>/
├── use-case.md                          (input — already exists)
├── job-map.md                           (input — already exists)
├── opportunity-scores.md                (input — already exists)
├── DECISION.md                          (output — sketches, comparison, recommendation, decision)
└── <id>-NN-<slug>/
    └── CONCEPT.md                       (output — full brief for the WINNER only)
```

- `<id>` = the use case ID from the root folder (e.g., `0024`)
- `NN` = the winning sketch's number (`01`, `02`, `03`)
- `<slug>` = lowercase, hyphenated version of the concept name
- Additional concept folders appear only when the user later asks to expand another sketch

### Source hashes

Compute a short hash for each input file with `shasum -a 256 <file> | cut -c1-12` and record them in the output frontmatter (`source_hashes`). Downstream tools use these to detect stale artifacts.

---

### File 1: `DECISION.md`

Target length: 120-200 lines total. This is a decision memo — if a section is ballooning, cut detail, don't add it.

```yaml
---
id: "<same id as the source use case>"
source_use_case: "<path to use-case.md>"
source_job_map: "<path to job-map.md>"
source_opportunity_scores: "<path to opportunity-scores.md>"
source_hashes:
  use-case.md: "<sha256-12>"
  job-map.md: "<sha256-12>"
  opportunity-scores.md: "<sha256-12>"
core_job: "<core functional job>"
title: "Concept Decision — <use case title>"
tags: [concept-decision, product-design]
sketches:
  - number: 1
    name: "<Sketch 1 Name>"
  - number: 2
    name: "<Sketch 2 Name>"
  - number: 3                                  # optional
    name: "<Sketch 3 Name>"                    # optional
decision:
  winner: <N>
  selected_by: "<user | auto-recommendation>"
  concept_path: "<id>-NN-<slug>/CONCEPT.md"
---
```

```markdown
# Concept Decision: [Core Functional Job]

## Source
- **Use Case**: [title and id] · **Job Map / Scores**: [ids] · **Growth Strategy**: [recommended strategy] · **Frequency**: [from use case]

## Design Inputs

- **Top clusters**: [name (score)], [name (score)], [name (score)]
- **Table stakes**: [IDs — one line]
- **Do not solve (overserved)**: [IDs — one line]
- **Persona constraints**: [2-4 bullets]
- **Alternative anti-patterns**: [2-4 bullets]

## Solution Mechanisms

### Cluster: [Name]
- **[Mechanism A]** — addresses [IDs]: [1-2 sentences]
- **[Mechanism B]** — addresses [IDs]: [1-2 sentences]

[repeat per cluster — compact: name, IDs, 1-2 sentences each]

## Sketches

### Sketch 1: [Name]
- **Pitch**: [one sentence]
- **Strategy**: [type] — [one line why]
- **Clusters & key outcomes**: [clusters; top outcome IDs]
- **Mechanisms**: [names from Solution Mechanisms]
- **Core loop**: [phase] → [phase] → [phase] → [phase]
- **Differentiation**: [one line — which axis]
- **Key risks**: [1-2 lines]

### Sketch 2: [Name]
[repeat pattern]

### Sketch 3: [Name]                            (if present)
[repeat pattern]

## Comparison

| | Sketch 1 | Sketch 2 | Sketch 3 |
|---|---|---|---|
| Strategy | | | |
| Clusters covered | [n/N] | [n/N] | [n/N] |
| Underserved outcomes | [n/total] | [n/total] | [n/total] |
| Table stakes covered | [n/total] | [n/total] | [n/total] |
| Dominant risk | [type — one phrase] | | |
| Frequency fit | [strong/moderate/weak] | | |

## Recommendation

**Pursue first**: [Sketch name]

[3-5 sentences of reasoning grounded in coverage, risk, strategy fit, persona constraints. One sentence on sequencing if applicable.]

## Decision

- **Winner**: Sketch [N] — [Name]
- **Selected by**: [user choice | auto-selected per recommendation (unattended mode)]
- **Full brief**: [<id>-NN-<slug>/CONCEPT.md](<id>-NN-<slug>/CONCEPT.md)
- **Expanding another sketch later**: ask to "expand sketch [N]" — the sketch and its mechanisms above are sufficient input.
```

---

### File 2: `<id>-NN-<slug>/CONCEPT.md` (winner only)

```yaml
---
id: "<use case id>-0<N>"
parent: "../DECISION.md"
concept_number: <N>
concept_name: "<Concept Name>"
strategy: "<differentiated / dominant / disruptive>"
core_job: "<core functional job>"
source_hashes:
  DECISION.md: "<sha256-12>"
  opportunity-scores.md: "<sha256-12>"
title: "Concept <N> — <Concept Name>"
tags: [app-concept, product-design]
---
```

```markdown
# Concept <N>: [Name]

> **Decision memo**: [DECISION.md](../DECISION.md)

## Pitch
[One sentence: what it does, for whom, how it's different]

## Strategic Positioning
- **Growth strategy**: [differentiated / dominant / disruptive]
- **Why this strategy**: [2-3 sentences]

## Outcome Coverage

| Category | Covered | Total | Coverage |
|----------|---------|-------|----------|
| Underserved outcomes | [n] | [total] | [%] |
| Table stakes | [n] | [total] | [%] |
| Opportunity clusters | [n] | [total] | [n of N] |
| Related jobs | [n] | [total] | [n of N] |

**Key outcomes addressed:**

| ID | Desired Outcome | Score | How addressed |
|----|----------------|-------|---------------|
| [id] | [outcome] | [score] | [which mechanism] |
| ... | ... | ... | ... |

## Core Mechanisms
[For each mechanism in this concept: name + 2-3 sentences on how it works here]

## Core Loop

**Model**: [Habit loop / Re-engagement loop / Job-completion loop] — chosen for [frequency from use case]

```
[Phase 1]: [description]
   ↓
[Phase 2]: [description]
   ↓
[Phase 3]: [description]
   ↓
[Phase 4]: [description]
   ↓
(next cycle)
```

**Outcome mapping:**
- [Phase 1] → addresses [outcome IDs]
- [Phase 2] → addresses [outcome IDs]
- [Phase 3] → addresses [outcome IDs]
- [Phase 4] → addresses [outcome IDs]

## Key Screens

**Screen 1: [Name]**
- **Purpose**: [job map step(s)]
- **Outcomes**: [IDs]
- **User sees**: [description]
- **User does**: [interaction]
- **Next**: [navigation]

[continue for 5-8 screens]

## Emotional Design Direction
[2-3 sentences on how the app should feel, referencing specific emotional/social jobs from the job map]

## Retention Audit

- **Return reason**: [what brings the user back after week one — mechanism/screen + moment, naming the Core Drives at work]
- **Intrinsic vs extrinsic**: [which dominates, why that fits (or threatens) this strategy]
- **Black-hat risk**: [loss/scarcity/FOMO mechanisms, if any, and what keeps them surgical]
- **Evergreen novelty**: [user activity generates novelty / retention depends on a content pipeline + its cost]
- **Weakest link**: [single most likely retention failure mode, one line]

[Optional — one recommended mechanism adjustment, traced to outcome IDs]

## What This Concept Does NOT Do
- [Anti-scope item 1 — grounded in overserved outcome or anti-use-case]
- [Anti-scope item 2]
- [Anti-scope item 3]
```

## Partial Runs

- **"Expand sketch N"** (a `DECISION.md` already exists): read `DECISION.md` plus the three source documents, run Step 6 for sketch N, create `<id>-NN-<slug>/CONCEPT.md`, and append a line to the `Decision` section noting the additional expansion. Do not redo sketches or comparison.
- **"Just the sketches"**: stop after Step 4 (`DECISION.md` written, Decision section says "pending — no winner selected yet").

## Quality Checklist

Before finalizing, verify:

**DECISION.md:**
- [ ] 2-3 sketches (or the user-requested count), each meaningfully different (differentiation axis named)
- [ ] Every sketch's mechanisms and outcome IDs trace to the opportunity scores
- [ ] Comparison table covers all sketches; risks are honest (not uniformly "Low")
- [ ] Recommendation is justified by data, not preference
- [ ] Decision section records the winner and how it was selected
- [ ] File stays in the 120-200 line range — it is a memo, not a report
- [ ] `source_hashes` frontmatter is present and computed from the actual files

**CONCEPT.md (winner):**
- [ ] Every feature/mechanism traces to specific outcome IDs (no ungrounded features)
- [ ] Table stakes are covered (skipping these = product failure)
- [ ] Overserved outcomes are explicitly excluded
- [ ] Core loop model matches the use case Frequency, loop is complete, phases map to outcome IDs
- [ ] Key screens cover onboarding, recurring use, and feedback/progress; content/interaction level, not pixel-level
- [ ] Retention Audit answers all five questions concretely (names actual mechanisms/screens, no generic claims); any recommended adjustment traces to outcome IDs
- [ ] Anti-scope is grounded in data (not arbitrary exclusions)
- [ ] Emotional/social jobs inform design direction, not features
- [ ] Frontmatter `parent` points to DECISION.md; DECISION.md links back

## Reference

For solution mechanism patterns, core loop design, and concept evaluation frameworks, see `references/concept-design-patterns.md`.

For the Octalysis Core Drives vocabulary used in the Retention Audit (drive definitions, game techniques by drive), see `references/octalysis-motivation-reference.md`.
