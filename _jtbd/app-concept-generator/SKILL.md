---
name: app-concept-generator
description: "Generates 2-3 mobile app product concept briefs from an EXISTING set of prioritized ODI opportunity scores — each brief traces back to the underserved outcomes and includes a core loop and screen-level descriptions. This is the THIRD stage of the JTBD flow: input is opportunity-scores.md, output is concept briefs. Use when the user has scored opportunities or underserved outcomes and wants to turn them into concrete app concepts grounded in that JTBD data — e.g. 'generate concepts from opportunity-scores.md', 'turn these underserved outcomes into product concepts', 'concept briefs with outcome traceability', 'ideate app solutions from the opportunity landscape'. Triggers on 'app concept', 'concept brief', 'product concept from outcomes', 'ideate from the opportunity scores'. Do NOT use this when there are no opportunity scores yet: decomposing a use case is the jtbd-job-map skill, scoring outcomes is opportunity-scorer, and running all three stages end-to-end is jtbd-pipeline. For a raw, un-analyzed app idea (persona / alternative / problem) use customer-use-case-expert; for writing a PRD use ios-mvp-prd-writing; for screen mockups or clickable prototypes use idea-to-canvas-screens or prd-to-html-prototype."
---

# Mobile App Concept Generator

Generate mobile app product concepts grounded in prioritized ODI opportunity data. This skill takes underserved outcome clusters and transforms them into concrete product concepts — each traceable back to the specific unmet needs it addresses. The output is not feature speculation but structured solution design with measurable links to the opportunity landscape.

## Position in the Pipeline

```
Use Case → Job Map → Opportunity Scores → **App Concepts** (this skill)
```

This is the creative leap — moving from "what's unmet" to "what could we build." The preceding skills ensured rigor in problem definition and prioritization. This skill channels that rigor into solution design so that every concept is justified by outcome data, not wishful thinking.

## Core Principle: Outcome-Traced Ideation

Every feature, screen, and interaction in a concept must trace back to one or more desired outcomes from the opportunity scores. If a feature cannot be linked to an underserved or table-stakes outcome, it does not belong in the concept.

This is **not** traditional brainstorming. The constraint is the value:
- Traditional: "What cool features could this app have?" → divergent, ungrounded
- Outcome-traced: "What mechanism could minimize the time it takes to transition from screen activity to sleep readiness?" → convergent, grounded

## Input

Three documents:
1. **opportunity-scores.md** — output of the Opportunity Scorer skill (scored outcomes, clusters, growth strategy recommendation, opportunity brief)
2. **job-map.md** — output of the Job Map Generator skill (core job, job map steps, related jobs, emotional/social jobs)
3. **use-case.md** — the original Use Case Map (Problem, Persona, Alternatives, Why, Frequency, Strategic Notes)

Read all three files completely before starting.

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
- Consider the persona's constraints — a mechanism that requires high activation energy at bedtime will fail
- Check against alternative anti-patterns — if willpower-based approaches fail for this persona, a mechanism that relies on willpower is not a mechanism
- Prefer mechanisms that create positive feedback loops over one-time interventions
- Consider how the mechanism interacts with the phone's existing capabilities (notifications, screen state, sensors, system APIs)

### Step 3: Assemble Product Concepts

Combine mechanisms into 2-3 distinct product concepts. Each concept is a coherent app vision with a clear strategic positioning.

**How to differentiate concepts:**

The concepts should represent meaningfully different strategic bets, not minor variations. Differentiate along one or more of these axes:

| Axis | Example variation |
|------|-------------------|
| **Strategy** | Concept A = differentiated (premium, full-featured); Concept B = disruptive (free, focused) |
| **Job scope** | Concept A = core job only; Concept B = core job + 2-3 related jobs (platform play) |
| **Intervention model** | Concept A = proactive (app initiates); Concept B = reactive (user initiates) |
| **Behavioral approach** | Concept A = friction-based (makes bad behavior harder); Concept B = reward-based (makes good behavior more appealing) |
| **Depth vs breadth** | Concept A = deep on one cluster; Concept B = moderate across multiple clusters |

**For each concept, define:**

1. **Concept name** — a working title (not a brand name, not a pun — a descriptive label)
2. **One-sentence pitch** — what this app does, for whom, and why it's different from alternatives
3. **Strategic positioning** — which growth strategy it embodies and why
4. **Outcome coverage map** — which underserved outcomes it addresses (by ID), which table stakes it matches, which overserved outcomes it skips
5. **Core mechanisms** — the 2-4 mechanisms from Step 2 that form this concept's backbone
6. **Core loop** — the repeating behavioral cycle that drives daily/regular use
7. **Key screens** — 5-8 screen descriptions that represent the essential user experience
8. **Emotional design direction** — how the app should feel, informed by emotional/social jobs
9. **What this concept deliberately does NOT do** — anti-scope, grounded in overserved outcomes and anti-use-cases from the use case

### Step 4: Define Core Loop for Each Concept

The core loop is the repeating behavioral cycle that creates habit and retention. For a nightly-use app, this is especially critical.

**Core loop structure:**
```
Trigger → Action → Variable Reward → Investment
```

- **Trigger**: What prompts the user to engage? (External: notification, time-based; Internal: feeling, routine)
- **Action**: What is the simplest behavior the user performs?
- **Variable Reward**: What does the user get that's satisfying and somewhat unpredictable?
- **Investment**: What does the user put in that makes the next cycle more valuable?

**Rules:**
- The trigger must fit the persona's context (e.g., bedtime trigger = time + location + phone-in-hand)
- The action must be lower-friction than the competing behavior (scrolling)
- The reward must address an emotional job from the job map
- The investment should create personalization or social commitment that raises switching cost

Map the core loop to specific desired outcomes — which outcomes does each phase of the loop serve?

### Step 5: Describe Key Screens

For each concept, describe 5-8 key screens that represent the essential user journey.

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
- Screens should cover the full core loop (trigger screen, action screen, reward screen, investment screen)
- Include the first-time experience (onboarding) — this addresses consumption chain outcomes
- Include the daily/nightly recurring experience
- Include at least one feedback/progress screen (addresses Monitor and Conclude steps)
- Describe content and interactions, not pixel-level visual design
- Consider the persona's context: screens used at bedtime should be dark-themed, minimal, low-stimulation

### Step 6: Motivation Design (Octalysis Analysis)

For each concept, analyze its motivational strength using the Octalysis Framework. This step ensures concepts don't just address the right outcomes but also sustain engagement over time.

**Process for each concept:**

1. **Score the 8 Core Drives (0-10)**: For each Core Drive, assess how strongly this concept activates it through its mechanisms, core loop, and screen design.
   - 0 = completely absent
   - 1-3 = weak or incidental
   - 4-6 = present and deliberate
   - 7-9 = strong, central to the concept
   - 10 = dominant, defines the experience

2. **Calculate Octalysis Score**: Square each Core Drive score and sum them. Scores below 150 indicate weak motivational design.

3. **Check White Hat / Black Hat balance**: Sum White Hat scores (CDs 1+2+3) vs. Black Hat scores (CDs 6+7+8). A concept that is all White Hat lacks urgency; all Black Hat causes burnout. Ideal: White Hat foundation with surgical Black Hat at conversion moments.

4. **Check Left Brain / Right Brain balance**: Sum Left Brain scores (CDs 2+4+6) vs. Right Brain scores (CDs 3+5+7). If skewed Left (extrinsic), engagement will plateau. Products need Right Brain (intrinsic) mechanics for long-term retention.

5. **Identify motivation gaps**: Any Core Drive scoring 0-1 is a gap. For each gap, recommend 1-2 specific game techniques from the reference that could strengthen it — but only if the technique can be linked to an existing outcome. Do not add ungrounded mechanics.

6. **Evergreen Mechanics check**: Does the concept contain at least one mechanism where the user's own creativity generates novelty? If not, flag that the concept depends on content updates for retention.

**Rules:**
- Not every Core Drive needs to be strong — a concept with 3-4 strong drives and clear gaps is better than one with all drives at 3-4
- Game technique recommendations must trace to specific underserved outcomes — do not add gamification for gamification's sake
- If a recommended technique would conflict with the concept's emotional design direction, note the tension and skip it

### Step 7: Evaluate and Compare Concepts

Create a comparison matrix showing how the concepts differ in outcome coverage, strategic positioning, and risk profile.

**Outcome coverage comparison:**
For each concept, count:
- Underserved outcomes addressed (from total underserved)
- Table stakes matched (from total table stakes)
- Opportunity clusters covered (from total clusters)
- Related jobs incorporated

**Risk assessment for each concept:**
- **Adoption risk**: How hard is it to get users to try this? (activation energy, competing with existing behavior)
- **Retention risk**: Will users come back? (core loop strength, habit potential)
- **Execution risk**: How hard is it to build? (technical complexity, platform API dependencies, content needs)
- **Market risk**: Is the opportunity real? (confidence from scoring, competitive response likelihood)

Rate each risk as Low / Medium / High with a one-sentence justification.

**Recommendation:**
Based on the comparison, recommend which concept to pursue first and why. Consider:
- Which concept addresses the highest-scoring opportunity cluster?
- Which has the strongest core loop for the given frequency (from use case)?
- Which has the lowest combined risk?
- Which best matches the recommended growth strategy?

## Output Format

Produce multiple files organized into a folder structure within the root folder (the same folder as the source documents).

### File Structure

```
<root folder>/
├── use-case.md                          (input — already exists)
├── job-map.md                           (input — already exists)
├── opportunity-scores.md                (input — already exists)
├── app-concepts-overview.md             (output — overview, comparison, recommendation)
├── <id>-01-<slug>/
│   └── concept.md                       (output — full concept brief)
├── <id>-02-<slug>/
│   └── concept.md                       (output — full concept brief)
└── <id>-03-<slug>/                      (optional — only if 3 concepts)
    └── concept.md                       (output — full concept brief)
```

- `<id>` = the use case ID from the root folder (e.g., `0024`)
- `<slug>` = lowercase, hyphenated version of the concept name (e.g., `0024-01-gentle-wind-down`)
- Create 2-3 concept folders depending on how many concepts are generated

---

### File 1: `app-concepts-overview.md`

This file contains the shared context (design inputs, solution mechanisms) and the cross-concept comparison, recommendation, and next steps.

#### Frontmatter

```yaml
---
id: "<same id as the source use case>"
source_use_case: "<path to use-case.md>"
source_job_map: "<path to job-map.md>"
source_opportunity_scores: "<path to opportunity-scores.md>"
core_job: "<core functional job>"
title: "App Concepts — <use case title>"
tags: [app-concepts, product-design]
concepts:
  - path: "<id>-01-<slug>/concept.md"
    name: "<Concept 1 Name>"
  - path: "<id>-02-<slug>/concept.md"
    name: "<Concept 2 Name>"
  - path: "<id>-03-<slug>/concept.md"         # optional
    name: "<Concept 3 Name>"                   # optional
---
```

#### Document Structure

```markdown
# App Concepts: [Core Functional Job]

## Source
- **Use Case**: [title and id]
- **Job Map**: [title and id]
- **Opportunity Scores**: [title and id]
- **Growth Strategy**: [recommended strategy from opportunity scores]

## Design Inputs Summary

### Top Opportunity Clusters
| # | Cluster Name | Combined Score | Key Outcomes |
|---|-------------|----------------|--------------|
| 1 | [name] | [score] | [IDs] |
| 2 | [name] | [score] | [IDs] |
| ... | ... | ... | ... |

### Table Stakes
[List of outcomes that must be matched — IDs and statements]

### Do Not Solve (Overserved)
[List of outcomes to deliberately skip — IDs and brief reason]

### Persona Constraints
[3-5 bullet points summarizing practical constraints on the solution]

### Alternative Anti-Patterns
[3-5 bullet points — what existing alternatives get wrong that this product must avoid]

## Solution Mechanisms

### Cluster: [Cluster 1 Name]

**Mechanism A: [Name]**
- Addresses: [outcome IDs]
- How it works: [2-3 sentences]
- Outcome coverage: [N of M]

**Mechanism B: [Name]**
- Addresses: [outcome IDs]
- How it works: [2-3 sentences]
- Outcome coverage: [N of M]

[repeat for each mechanism]

### Cluster: [Cluster 2 Name]
[repeat pattern]

[repeat for each cluster]

---

## Concepts

| # | Concept | Strategy | Clusters Covered | Concept Brief |
|---|---------|----------|------------------|---------------|
| 1 | [Name] | [differentiated / dominant / disruptive] | [n of N] | [<id>-01-<slug>/concept.md](<id>-01-<slug>/concept.md) |
| 2 | [Name] | [strategy] | [n of N] | [<id>-02-<slug>/concept.md](<id>-02-<slug>/concept.md) |
| 3 | [Name] | [strategy] | [n of N] | [<id>-03-<slug>/concept.md](<id>-03-<slug>/concept.md) |

---

## Concept Comparison

### Outcome Coverage Matrix

| Metric | Concept 1 | Concept 2 | Concept 3 |
|--------|-----------|-----------|-----------|
| Underserved outcomes | [n/total] | [n/total] | [n/total] |
| Table stakes | [n/total] | [n/total] | [n/total] |
| Clusters covered | [n/N] | [n/N] | [n/N] |
| Related jobs | [n/N] | [n/N] | [n/N] |
| Total outcome coverage | [%] | [%] | [%] |

### Risk Matrix

| Risk | Concept 1 | Concept 2 | Concept 3 |
|------|-----------|-----------|-----------|
| Adoption | [L/M/H] — [reason] | [L/M/H] — [reason] | [L/M/H] — [reason] |
| Retention | [L/M/H] — [reason] | [L/M/H] — [reason] | [L/M/H] — [reason] |
| Execution | [L/M/H] — [reason] | [L/M/H] — [reason] | [L/M/H] — [reason] |
| Market | [L/M/H] — [reason] | [L/M/H] — [reason] | [L/M/H] — [reason] |

### Motivation Comparison (Octalysis)

| Core Drive | Concept 1 | Concept 2 | Concept 3 |
|-----------|-----------|-----------|-----------|
| CD1: Epic Meaning | [0-10] | [0-10] | [0-10] |
| CD2: Accomplishment | [0-10] | [0-10] | [0-10] |
| CD3: Creativity & Feedback | [0-10] | [0-10] | [0-10] |
| CD4: Ownership | [0-10] | [0-10] | [0-10] |
| CD5: Social Influence | [0-10] | [0-10] | [0-10] |
| CD6: Scarcity | [0-10] | [0-10] | [0-10] |
| CD7: Unpredictability | [0-10] | [0-10] | [0-10] |
| CD8: Loss & Avoidance | [0-10] | [0-10] | [0-10] |
| **Octalysis Score** | [sum of squares] | [sum of squares] | [sum of squares] |
| White Hat (1+2+3) | [sum] | [sum] | [sum] |
| Black Hat (6+7+8) | [sum] | [sum] | [sum] |
| Left Brain (2+4+6) | [sum] | [sum] | [sum] |
| Right Brain (3+5+7) | [sum] | [sum] | [sum] |
| Evergreen Mechanic? | [yes/no] | [yes/no] | [yes/no] |

### Strategic Fit

| Dimension | Concept 1 | Concept 2 | Concept 3 |
|-----------|-----------|-----------|-----------|
| Growth strategy | [type] | [type] | [type] |
| Job scope | [core only / core + related] | ... | ... |
| Intervention model | [proactive / reactive] | ... | ... |
| Habit potential | [daily / weekly / ...] | ... | ... |
| Monetization path | [brief note] | ... | ... |

## Recommendation

**Start with**: [Concept name]

**Reasoning**: [3-5 sentences explaining why this concept should be pursued first, referencing outcome coverage, risk profile, strategic fit with the growth strategy, and alignment with persona constraints]

**Sequence**: [If applicable — suggest an order for pursuing the other concepts, e.g., "Start with Concept 1 as MVP, evolve toward Concept 2 as the platform play after validating core loop retention"]

## Next Steps

1. [Specific validation action — e.g., "Prototype the [key screen] and test with 5 users from the persona"]
2. [Specific technical investigation — e.g., "Evaluate iOS Screen Time API access for [mechanism]"]
3. [Specific design action — e.g., "Design the core loop screens in high fidelity"]
4. [Specific business action — e.g., "Research monetization precedents in the [category] app space"]
```

---

### File 2-4: `concept-<N>-<slug>/concept.md`

Each concept gets its own folder and file containing the full concept brief.

#### Frontmatter

```yaml
---
id: "<same id as the source use case>-0<N>"
parent: "<path to app-concepts-overview.md>"
concept_number: <N>
concept_name: "<Concept Name>"
strategy: "<differentiated / dominant / disruptive>"
core_job: "<core functional job>"
title: "Concept <N> — <Concept Name>"
tags: [app-concept, product-design]
---
```

#### Document Structure

```markdown
# Concept <N>: [Name]

> **Parent overview**: [app-concepts-overview.md](../app-concepts-overview.md)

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
[For each mechanism included in this concept:]

**[Mechanism Name]**
[2-3 sentences on how it works within this concept]

## Core Loop

```
Trigger: [what initiates the loop]
   ↓
Action: [what the user does]
   ↓
Reward: [what the user gets]
   ↓
Investment: [what the user puts in]
   ↓
(next cycle)
```

**Outcome mapping:**
- Trigger → addresses [outcome IDs]
- Action → addresses [outcome IDs]
- Reward → addresses [outcome IDs]
- Investment → addresses [outcome IDs]

## Key Screens

**Screen 1: [Name]**
- **Purpose**: [job map step(s)]
- **Outcomes**: [IDs]
- **User sees**: [description]
- **User does**: [interaction]
- **Next**: [navigation]

**Screen 2: [Name]**
[repeat pattern]

[continue for 5-8 screens]

## Emotional Design Direction
[2-3 sentences on how the app should feel, referencing specific emotional/social jobs from the job map]

## Motivation Design (Octalysis)

### Core Drive Scores

| Core Drive | Score (0-10) | Reasoning |
|-----------|-------------|-----------|
| CD1: Epic Meaning & Calling | [score] | [which mechanisms/screens activate this and how] |
| CD2: Development & Accomplishment | [score] | [reasoning] |
| CD3: Empowerment of Creativity & Feedback | [score] | [reasoning] |
| CD4: Ownership & Possession | [score] | [reasoning] |
| CD5: Social Influence & Relatedness | [score] | [reasoning] |
| CD6: Scarcity & Impatience | [score] | [reasoning] |
| CD7: Unpredictability & Curiosity | [score] | [reasoning] |
| CD8: Loss & Avoidance | [score] | [reasoning] |

**Octalysis Score**: [sum of squared scores] / 800

### Balance Check
- **White Hat (CDs 1+2+3)**: [sum] — [assessment: strong/weak, implication]
- **Black Hat (CDs 6+7+8)**: [sum] — [assessment]
- **Left Brain (CDs 2+4+6)**: [sum] — [assessment]
- **Right Brain (CDs 3+5+7)**: [sum] — [assessment]

### Motivation Gaps & Recommendations
[For each Core Drive scoring 0-1, recommend a specific game technique that could strengthen it, linked to an existing underserved outcome. If no technique fits without adding ungrounded features, note that the gap is acceptable for this concept's strategy.]

| Weak Drive | Recommended Technique | Linked Outcome(s) | Implementation Note |
|-----------|----------------------|-------------------|-------------------|
| [CD#] | [technique name] | [outcome IDs] | [how it fits the concept] |

### Evergreen Mechanics
[Does this concept have at least one mechanism where the user's creativity generates novelty? Describe it, or flag the gap and its retention implications.]

## What This Concept Does NOT Do
- [Anti-scope item 1 — grounded in overserved outcome or anti-use-case]
- [Anti-scope item 2]
- [Anti-scope item 3]
```

## Quality Checklist

Before finalizing, verify:

- [ ] Every feature/mechanism traces to specific outcome IDs (no ungrounded features)
- [ ] Table stakes are covered in all concepts (skipping these = product failure)
- [ ] Overserved outcomes are explicitly excluded (no wasted effort)
- [ ] Concepts are meaningfully different from each other (not minor variations)
- [ ] Core loops are complete (trigger → action → reward → investment)
- [ ] Core loops account for the persona's context and constraints
- [ ] Key screens cover onboarding, recurring use, and feedback/progress
- [ ] Screen descriptions are at content/interaction level, not pixel-level design
- [ ] Anti-scope is defined and grounded in data (not arbitrary exclusions)
- [ ] Risk assessment is honest (not uniformly "Low")
- [ ] Recommendation is justified by data, not preference
- [ ] Alternative anti-patterns are avoided in all concepts
- [ ] Emotional/social jobs inform design direction, not features
- [ ] Each concept has Octalysis Core Drive scores with reasoning (no naked numbers)
- [ ] White Hat / Black Hat and Left / Right Brain balance is assessed for each concept
- [ ] Motivation gap recommendations trace to specific underserved outcomes (no ungrounded gamification)
- [ ] Evergreen Mechanics presence is assessed for each concept
- [ ] Overview includes Motivation Comparison table across all concepts
- [ ] At least 2 concepts, maximum 3
- [ ] Each concept is in its own folder (`concept-<N>-<slug>/concept.md`)
- [ ] Overview file links to all concept files and vice versa
- [ ] Concept frontmatter includes `parent` path back to overview

## Reference

For solution mechanism patterns, core loop design, and concept evaluation frameworks, see `references/concept-design-patterns.md`.

For the Octalysis motivation framework, 8 Core Drives, game techniques by drive, and experience phase design, see `references/octalysis-motivation-reference.md`.
