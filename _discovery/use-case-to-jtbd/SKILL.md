---
name: use-case-to-jtbd
description: "Turns a single use-case.md into a complete JTBD analysis in one pass — first decomposes the use case into a Job Map (core functional job, 8-step Universal Job Map with desired outcome statements, related / emotional / social jobs, consumption chain) using the Outcome-Driven Innovation (ODI) framework, then scores every desired outcome with the ODI Opportunity Algorithm (importance × satisfaction) to produce a ranked opportunity landscape with underserved / overserved zones and a growth-strategy recommendation. Combines what were previously two stages (job-map + opportunity-scoring) into one skill. Outputs two files: job-map.md and opportunity-scores.md. Use whenever the user has a use case and wants the jobs, outcomes, AND their prioritization — e.g. 'decompose this use case into a job map and score it', 'run the JTBD / ODI analysis on this use case', 'what are the steps, outcomes, and where's the white space', 'turn use-case.md into a scored opportunity landscape'. Triggers on 'job map', 'desired outcomes', 'ODI decomposition', 'opportunity score', 'importance vs satisfaction', 'underserved / overserved', 'opportunity landscape'. Do NOT use this to generate app concepts from the scores (that's the jtbd-to-concepts skill), to run the full discovery pipeline end-to-end (pp-discovery), or to define the use case itself (use-case)."
---

# Use Case → JTBD (Job Map + Opportunity Scores)

Transform a Use Case Map into a complete JTBD analysis in a single pass. The use case describes an **opportunity** (problem + persona + alternatives). This skill:

1. **Phase 1 — Job Map**: decomposes that opportunity into the **jobs** users are trying to get done and the **measurable outcomes** they use to judge success, using the Outcome-Driven Innovation (ODI) framework.
2. **Phase 2 — Opportunity Scoring**: scores every desired outcome (importance × satisfaction) against current alternatives to reveal exactly **where to focus** — the underserved white space, the table stakes, the overserved fat.

It turns one fuzzy problem into 40–80 precise, measurable points of intervention, then ranks them.

## What this produces

Two files, written in the same folder as the source use case:

- **`job-map.md`** — Core Functional Job, the 8-step Universal Job Map with desired outcome statements, Related Jobs, Emotional & Social Jobs (with Octalysis Core Drive mapping), and the Consumption Chain.
- **`opportunity-scores.md`** — Alternative Capability Matrix, every outcome scored (Imp / Sat / Score / Zone / Reasoning), the opportunity landscape (distribution, underserved / overserved / table stakes), opportunity clusters, step-level analysis, a growth-strategy recommendation, and a self-contained opportunity brief.

## Input

A `use-case.md` file following the Use Case Map format (Problem, Persona, Alternatives, Why, Frequency, Strategic Notes). If the folder has no `use-case.md`, fall back to the single `*.md` whose frontmatter is tagged `use-case`. Read the full file before starting.

## Language

Conduct the entire workflow and produce all artifacts in English, regardless of the language the user writes in. The ODI framework uses English terminology, and desired outcome statements must follow a precise English-language format.

## Order of operations

Run Phase 1 to completion and write `job-map.md` first — Phase 2 scores the outcomes that Phase 1 produces. Then run Phase 2 against the job map plus the original use case and write `opportunity-scores.md`. Do not interleave; the scoring depends on the finished job map.

---

# Phase 1 — Job Map (ODI decomposition)

### Step 1: Define the Core Functional Job

Read the use case's Problem and Persona sections. Extract the core functional job — the fundamental task the user is trying to accomplish.

**Rules for a well-defined job:**
- **Solution-agnostic** — no reference to any product, app, technology, or specific method
- **Stable over time** — the job existed before smartphones and will exist after them
- **Right altitude** — not too narrow (a single action) and not too broad (an entire life domain)
- **Purely functional** — no emotions, social aspirations, or desired outcomes mixed in
- **Format**: verb + object of the verb (noun) + contextual clarifier

**Altitude calibration:**
- Too narrow: "Put the phone down before bed" (one action, not the full job)
- Too broad: "Maintain good health" (too many sub-jobs, impossible to map)
- Right altitude: "Transition from daytime wakefulness to restful sleep" (complete job, solution-agnostic, mappable)

**Process:**
1. Read the Problem section — identify what the user is ultimately trying to accomplish (not what they're struggling with)
2. Read the Persona section — understand the context and constraints
3. Draft the job statement
4. Validate: Is it solution-free? Stable? Right altitude? Purely functional?
5. Present the job statement and briefly explain why this altitude was chosen

### Step 2: Build the Universal Job Map

Decompose the core functional job into 8 process steps. For each step, describe what the user is trying to accomplish **in the context of the core job defined in Step 1**.

The 8 steps of the Universal Job Map:

| Step | What happens | Key question |
|------|-------------|--------------|
| **1. Define** | Plan, select, determine what's needed | What must the user determine, plan, or decide before starting? |
| **2. Locate** | Gather inputs, information, materials | What inputs, tools, or information must the user find or assemble? |
| **3. Prepare** | Set up, organize, arrange the environment | What setup, arrangement, or preparation is needed? |
| **4. Confirm** | Validate readiness, prioritize, make final decisions | What must the user verify or decide before executing? |
| **5. Execute** | Perform the core action | What is the central activity the user performs? |
| **6. Monitor** | Track progress, verify conditions | What does the user check, track, or watch during execution? |
| **7. Modify** | Make adjustments, corrections, handle exceptions | What adjustments or corrections does the user make? |
| **8. Conclude** | Finish, store results, evaluate success | How does the user finish, capture results, or assess outcomes? |

**Process:**
1. Walk through each step, asking: "In the context of [core job], what is the user doing at this stage?"
2. Write 2-4 sentences per step describing the activities
3. Not every job uses all 8 steps equally — some steps may be minimal. Note this, but still map them.
4. Ground each step in the specific persona and context from the use case — do not write generic descriptions

### Step 3: Generate Desired Outcome Statements

For each job map step, generate desired outcome statements — the metrics users use to judge success at that step.

**Desired Outcome Statement format (mandatory):**
```
[Direction] + the [metric] + [object of control] + [contextual clarifier]
```

**Direction** is always one of: Minimize, Maximize, Reduce, Increase
**Metric** is what is being measured: time, likelihood, number, frequency, effort, degree, amount
**Object of control** describes what is being minimized/maximized
**Contextual clarifier** specifies when/where this matters

**Examples:**
- "Minimize the time it takes to determine the ideal sleep time given the next day's schedule"
- "Minimize the likelihood of encountering stimulating content that delays the transition to sleep"
- "Reduce the effort required to shift from active screen engagement to a passive wind-down activity"
- "Minimize the number of decisions required to start the sleep preparation routine"

**Anti-patterns (reject these):**
- "I want a dark mode" — this is a solution, not an outcome
- "Feel less anxious about tomorrow" — this is an emotional job, not a functional outcome
- "Faster app loading" — too vague, no object of control, no context
- "Be able to set a timer" — this is a feature, not an outcome

**Rules:**
- Generate 3-10 desired outcomes per job map step — density proportional to the step's complexity for this job, not a uniform quota. Padding a thin step to hit a number produces redundant outcomes, which the checklist forbids.
- Total across all steps: aim for 40-80 outcomes
- Each outcome must be measurable, controllable, actionable, solution-free, and stable over time
- Each outcome must be specific to the persona and context in the use case
- Outcomes must be mutually exclusive (no two say the same thing in different words)
- Assign a sequential ID to each outcome for traceability (e.g., DEF-01, LOC-01, PREP-01...)

### Step 4: Identify Related Jobs

From the use case's Problem, Persona, and Strategic Notes, identify 5-15 related functional jobs the user tries to accomplish alongside or in connection with the core job.

**Format**: verb + object + contextual clarifier (same as core job, but these are adjacent jobs, not sub-steps)

**Examples for a bedtime scroll use case:**
- "Plan the next day's schedule before sleeping"
- "Stay informed about news and social updates"
- "Decompress from the day's stress"
- "Connect with friends and family"
- "Manage alarm and wake-up settings"

**Why this matters:** Each related job is a potential feature expansion or integration point. Products that address related jobs alongside the core job become platforms.

### Step 5: Capture Emotional and Social Jobs

From the Persona and Why sections of the use case, extract:

**Emotional Jobs** — how the user wants to feel (or avoid feeling):
- Format: "Feel [emotion]" or "Avoid feeling [emotion]"
- Example: "Feel in control of my evening routine", "Avoid feeling guilty about wasted time"

**Social Jobs** — how the user wants to be perceived:
- Format: "Be perceived as [attribute]" or "Avoid being perceived as [attribute]"
- Example: "Be perceived as a disciplined person", "Avoid being perceived as phone-addicted"

Generate 5-15 emotional jobs and 3-8 social jobs.

**Core Drive Mapping** — For each emotional and social job, identify the primary Octalysis Core Drive it maps to. This makes the emotional dimension systematic and feeds into downstream motivation analysis (app concept generation).

| Emotional Job Pattern | Primary Core Drive |
|----------------------|-------------------|
| Feel in control, autonomous, empowered | CD3: Empowerment of Creativity & Feedback |
| Feel competent, progressing, achieving | CD2: Development & Accomplishment |
| Feel part of something meaningful, purposeful | CD1: Epic Meaning & Calling |
| Feel connected, belonging, accepted | CD5: Social Influence & Relatedness |
| Feel ownership, investment, personalization | CD4: Ownership & Possession |
| Avoid missing out, losing progress | CD8: Loss & Avoidance |
| Feel curious, surprised, engaged | CD7: Unpredictability & Curiosity |
| Feel exclusive, special, elite | CD6: Scarcity & Impatience |
| Avoid embarrassment, judgment | CD8 + CD5 |
| Feel proud, recognized for achievement | CD2 + CD1 |

Use this mapping table as a guide — some jobs may map to multiple Core Drives. Assign the single most dominant one as primary.

### Step 6: Map the Consumption Chain

Define desired outcomes for the product lifecycle — how users interact with any solution to this job, from discovery to departure:

| Stage | Key question |
|-------|-------------|
| **Discover** | How do users find out a solution exists? |
| **Evaluate** | How do users decide whether to try it? |
| **Onboard** | What happens in the first session? |
| **Learn** | How do users learn to use it effectively? |
| **Use daily** | What is the recurring interaction? |
| **Troubleshoot** | What goes wrong and how do users fix it? |
| **Integrate** | How does it fit with other tools/habits? |
| **Leave** | What happens if they stop using it? |

For each stage, write 2-5 desired outcome statements using the same format as Step 3. Use prefix CONS- for IDs (e.g., CONS-01).

### Write `job-map.md`

Produce a `job-map.md` file in a folder alongside the source use case.

**Frontmatter:**

```yaml
---
id: "<same id as the source use case>"
source_use_case: "<path to source use-case.md>"
source_hashes:
  use-case.md: "<sha256-12>"
core_job: "<the core functional job statement from Step 1>"
title: "JTBD Job Map — <use case title>"
tags: [job-map, jtbd]
---

Compute each hash with `shasum -a 256 <file> | cut -c1-12`. Downstream tools compare these hashes to detect stale artifacts.
```

**Document structure:**

```markdown
# JTBD Job Map: [Core Functional Job]

## Source
- **Use Case**: [title and id from source]
- **Persona**: [one-line summary from source]
- **Problem**: [one-line summary from source]

## Core Functional Job

[Job statement from Step 1]

[2-3 sentences explaining the altitude choice and job boundaries — what's included and what's explicitly outside scope]

## Universal Job Map

### 1. Define
[Description of what the user does at this step]

| ID | Desired Outcome |
|----|----------------|
| DEF-01 | [outcome statement] |
| DEF-02 | [outcome statement] |
| ... | ... |

### 2. Locate
[Description]

| ID | Desired Outcome |
|----|----------------|
| LOC-01 | [outcome statement] |
| ... | ... |

### 3. Prepare
[repeat pattern]

### 4. Confirm
[repeat pattern]

### 5. Execute
[repeat pattern]

### 6. Monitor
[repeat pattern]

### 7. Modify
[repeat pattern]

### 8. Conclude
[repeat pattern]

## Related Jobs

| # | Related Job |
|---|------------|
| RJ-01 | [job statement] |
| RJ-02 | [job statement] |
| ... | ... |

## Emotional Jobs

| # | Emotional Job | Core Drive |
|---|--------------|-----------|
| EJ-01 | [statement] | [CD#: name] |
| ... | ... | ... |

## Social Jobs

| # | Social Job | Core Drive |
|---|-----------|-----------|
| SJ-01 | [statement] | [CD#: name] |
| ... | ... | ... |

## Consumption Chain

### Discover
| ID | Desired Outcome |
|----|----------------|
| CONS-01 | [outcome statement] |
| ... | ... |

### Evaluate
[repeat pattern]

### Onboard
[repeat pattern]

### Learn
[repeat pattern]

### Use Daily
[repeat pattern]

### Troubleshoot
[repeat pattern]

### Integrate
[repeat pattern]

### Leave
[repeat pattern]

## Summary

- **Core Job**: [job statement]
- **Total Desired Outcomes**: [count across all job map steps]
- **Total Consumption Chain Outcomes**: [count]
- **Related Jobs**: [count]
- **Emotional Jobs**: [count]
- **Social Jobs**: [count]
- **Steps with highest outcome density**: [list the 2-3 steps with the most outcomes — these are likely the most complex parts of the job]
```

---

# Phase 2 — Opportunity Scoring

Now score the outcomes from the job map you just wrote. You have two inputs in hand: the finished `job-map.md` and the original `use-case.md` (for alternatives, persona, problem context).

## Core concept

The Opportunity Algorithm: `Score = Importance + max(Importance - Satisfaction, 0)`

- **Importance** (1-10): How critical this outcome is to the user when executing the job
- **Satisfaction** (1-10): How well current alternatives achieve this outcome
- **Opportunity Score**: The higher the score, the bigger the gap between what matters and what exists

| Score | Zone | Meaning |
|-------|------|---------|
| 15+ | Extreme opportunity | Users care deeply, nothing serves them — highest-value targets |
| 12-14.9 | High opportunity | Strong unmet needs — primary innovation zone |
| 10-11.9 | Moderate opportunity | Underserved — solid targets for differentiation |
| 6-9.9 | Appropriately served | Current alternatives handle these adequately |
| < 6 (Sat >> Imp) | Overserved | Users don't care much but solutions over-deliver — simplify here |

## Analytical approach: Expert Surrogate Scoring

In a full ODI engagement, importance and satisfaction scores come from surveying 180-3,000 users. This skill uses an **expert surrogate** approach instead: systematically estimating scores by analyzing the use case's alternatives, persona behavior, and problem context.

This is less precise than a real survey but radically better than unstructured intuition because:
1. Every outcome gets explicit, comparable scores (not "this feels important")
2. Scoring is grounded in specific alternative analysis (not abstract guessing)
3. The reasoning is documented and auditable

**Critical rule:** Always document the reasoning behind each score. A score without reasoning is a guess. A score with reasoning is a hypothesis that can be validated.

### Step 0 (optional): Market reality check

**Off by default.** Run this step only when the user explicitly asks to ground the scoring in market data (e.g., "with market check", "validate the alternatives against real apps", "--market-check"). Never run it unprompted inside the pp-discovery pipeline.

When requested: use the `app-intelligence` skill (Appfigures Explorer) to scan the real competitive landscape for this job — the top apps in the relevant category/keywords, their traction, and what capabilities they actually ship. Use the findings to (a) extend or correct the use case's Alternatives list before building the capability matrix, and (b) calibrate Satisfaction scores against what shipping products actually deliver rather than what the use case author remembered. Cite what was scanned in the `Confidence & Limitations` section and raise the stated confidence level accordingly. If the scan fails or the skill is unavailable, say so and fall back to the standard expert-surrogate approach.

### Step 1: Build the Alternative Capability Matrix

Before scoring any outcomes, create a structured understanding of what current alternatives can and cannot do.

**Process:**
1. Read the Alternatives section of the use case
2. For each major alternative (typically 4-7), describe:
   - What it does well (which job steps it serves)
   - What it does poorly or not at all
   - Where it creates friction, failure, or frustration
   - Its inherent structural limitations (why it can't improve easily)
3. Create an Alternative Capability Matrix — a table mapping each alternative to the job map steps it addresses

**Output format:**

```markdown
## Alternative Capability Matrix

| Alternative | Define | Locate | Prepare | Confirm | Execute | Monitor | Modify | Conclude | Structural Limitation |
|-------------|--------|--------|---------|---------|---------|---------|--------|----------|-----------------------|
| [Alt 1]     | [0-2]  | [0-2]  | ...     | ...     | ...     | ...     | ...    | ...      | [why it can't improve] |
| [Alt 2]     | ...    | ...    | ...     | ...     | ...     | ...     | ...    | ...      | ...                    |
```

Score each cell 0 (not addressed), 1 (partially addressed), or 2 (well addressed). This matrix becomes the foundation for satisfaction scoring in Step 2.

### Step 2: Score Each Desired Outcome

For every desired outcome in the job map, assign Importance (1-10) and Satisfaction (1-10) scores. **This includes the consumption chain outcomes (CONS-*)** — they are scored with the same algorithm and appear in their own section of the output. Consumption chain gaps (e.g., nothing helps users evaluate or onboard) are real opportunities that feed directly into concept and onboarding design downstream.

**Importance scoring guide:**

| Score | Meaning | Signals to look for |
|-------|---------|---------------------|
| 9-10 | Critical — job fails without this | Mentioned in Problem section as core pain; affects every session; directly impacts the job's primary success metric |
| 7-8 | High — significantly impacts job success | Mentioned by persona as a frustration; affects most sessions; causes noticeable quality degradation when unmet |
| 5-6 | Moderate — matters but not decisive | Affects some sessions; persona would notice improvement but doesn't complain about current state |
| 3-4 | Low — nice to have | Rarely affects job success; peripheral to the core problem |
| 1-2 | Minimal — barely relevant | Theoretical concern only; persona wouldn't notice |

**Satisfaction scoring guide (based on alternative analysis):**

| Score | Meaning | Signals to look for |
|-------|---------|---------------------|
| 9-10 | Fully satisfied | Multiple alternatives solve this well; no complaints; mature solution space |
| 7-8 | Mostly satisfied | At least one alternative handles this adequately; minor friction remains |
| 5-6 | Partially satisfied | Alternatives attempt this but with significant limitations or workarounds |
| 3-4 | Poorly satisfied | Alternatives barely address this; users rely on willpower or manual effort |
| 1-2 | Not satisfied | No alternative addresses this; users have no real solution |

**Process for each outcome:**
1. Read the outcome statement
2. **Importance**: Judge based on how central this outcome is to the core problem and persona described in the use case
3. **Satisfaction**: Judge based on the Alternative Capability Matrix — how well do current alternatives collectively achieve this outcome?
4. **Calculate**: Score = Importance + max(Importance - Satisfaction, 0)
5. **Document reasoning**: 1-2 sentences explaining the scores, referencing specific alternatives or persona details

**Rules:**
- Do not default to high importance for everything — this destroys signal. Force-rank: no more than 30% of outcomes should score 9-10 on importance.
- Satisfaction should reflect the BEST available alternative for that specific outcome, not the average.
- When uncertain, bias satisfaction DOWN (toward underserved) — it's better to investigate a false positive than to miss a real opportunity.

### Step 3: Classify and Cluster Outcomes

Group scored outcomes into zones and identify clusters.

**Zone classification:**
- **Underserved** (Score >= 10): These are the opportunities. Sort by score descending.
- **Table Stakes** (Importance >= 7, Satisfaction >= 7): Must-match features — competitors handle these well, users expect them. Not a differentiation opportunity.
- **Overserved** (Satisfaction - Importance >= 3): Existing solutions over-deliver here. Opportunity for cost reduction or simplification.
- **Appropriately Served** (everything else): No urgent action needed.

**Cluster identification:**
Look for groups of 3-8 underserved outcomes that share a theme or job map step. These clusters represent addressable opportunity spaces — a product feature or capability that could serve multiple unmet needs simultaneously.

For each cluster:
1. Name it (2-4 words describing the theme)
2. List the outcomes it contains (by ID)
3. Sum the opportunity scores
4. Describe what a solution addressing this cluster would need to do (in outcome terms, not feature terms)

### Step 4: Analyze the Opportunity Landscape

Synthesize findings into a strategic picture.

**Assess the market condition:**
- If most outcomes are underserved → the market is ripe for a **differentiated** strategy (better, possibly more expensive)
- If outcomes split between underserved and overserved → opportunity for a **disruptive** strategy (simpler, cheaper for overserved; better for underserved)
- If many outcomes are table stakes with few underserved → market is mature; look for **niche segments** or **adjacent jobs**
- If underserved outcomes cluster around specific job steps → opportunity to **expand job coverage** (address steps competitors ignore)

**Identify the recommended growth strategy** using the JTBD Growth Strategy Matrix:

| Strategy | When to recommend |
|----------|-------------------|
| **Differentiated** | Many underserved outcomes; users willing to pay for better; current alternatives are feature-poor |
| **Dominant** | Technology enables both better AND cheaper; automation can replace manual alternatives |
| **Disruptive** | Overserved segment exists (paying for features they don't need); simpler/cheaper solution viable |

**Assess the competitive gap:**
- Which job map steps have the HIGHEST concentration of underserved outcomes? These are the steps where competitors are weakest.
- Which steps are table stakes? These must be matched but won't differentiate.
- Are there entire steps with NO alternative coverage? These are blue-ocean opportunities.

### Step 5: Generate Opportunity Brief

Synthesize everything into a concise strategic summary that bridges to solution ideation.

The brief should answer:
1. **Where are the biggest opportunities?** (top 3 clusters with scores)
2. **What strategy should a product pursue?** (growth strategy + reasoning)
3. **What must a minimum viable product address?** (table stakes + top underserved cluster)
4. **What should a product NOT try to do?** (overserved outcomes, appropriately served areas)
5. **What related jobs amplify the opportunity?** (from the job map's related jobs list, which ones align with underserved clusters)

### Write `opportunity-scores.md`

Produce an `opportunity-scores.md` file in the same folder as the job map.

**Frontmatter:**

```yaml
---
id: "<same id as the source use case>"
source_use_case: "<path to use-case.md>"
source_job_map: "<path to job-map.md>"
source_hashes:
  use-case.md: "<sha256-12>"
  job-map.md: "<sha256-12>"
core_job: "<core functional job from the job map>"
title: "Opportunity Scores — <use case title>"
tags: [opportunity-scores, odi]
---
```

**Document structure:**

```markdown
# Opportunity Scores: [Core Functional Job]

## Source
- **Use Case**: [title and id]
- **Job Map**: [title and id]
- **Persona**: [one-line summary]
- **Scoring Method**: Expert surrogate analysis based on [N] alternatives

## Alternative Capability Matrix

| Alternative | Define | Locate | Prepare | Confirm | Execute | Monitor | Modify | Conclude | Structural Limitation |
|-------------|--------|--------|---------|---------|---------|---------|--------|----------|-----------------------|
| ...         | ...    | ...    | ...     | ...     | ...     | ...     | ...    | ...      | ...                   |

## Scored Outcomes

### 1. Define

| ID | Desired Outcome | Imp | Sat | Score | Zone | Reasoning |
|----|----------------|-----|-----|-------|------|-----------|
| DEF-01 | [outcome] | [1-10] | [1-10] | [calc] | [zone] | [1-2 sentences] |
| ... | ... | ... | ... | ... | ... | ... |

### 2. Locate
[repeat pattern]

### 3. Prepare
[repeat pattern]

### 4. Confirm
[repeat pattern]

### 5. Execute
[repeat pattern]

### 6. Monitor
[repeat pattern]

### 7. Modify
[repeat pattern]

### 8. Conclude
[repeat pattern]

### Consumption Chain

| ID | Desired Outcome | Imp | Sat | Score | Zone | Reasoning |
|----|----------------|-----|-----|-------|------|-----------|
| CONS-01 | [outcome] | [1-10] | [1-10] | [calc] | [zone] | [1-2 sentences] |
| ... | ... | ... | ... | ... | ... | ... |

## Opportunity Landscape

### Distribution Summary

| Zone | Count | % of Total | Avg Score |
|------|-------|-----------|-----------|
| Extreme (15+) | [n] | [%] | [avg] |
| High (12-14.9) | [n] | [%] | [avg] |
| Moderate (10-11.9) | [n] | [%] | [avg] |
| Appropriately Served | [n] | [%] | [avg] |
| Table Stakes | [n] | [%] | — |
| Overserved | [n] | [%] | — |

### Underserved Outcomes (Score >= 10, ranked)

| Rank | ID | Desired Outcome | Score | Job Step |
|------|----|----------------|-------|----------|
| 1 | [id] | [outcome] | [score] | [step] |
| 2 | ... | ... | ... | ... |
| ... | ... | ... | ... | ... |

### Overserved Outcomes (Satisfaction >> Importance)

| ID | Desired Outcome | Imp | Sat | Gap | Job Step |
|----|----------------|-----|-----|-----|----------|
| [id] | [outcome] | [imp] | [sat] | [sat-imp] | [step] |

### Table Stakes (Imp >= 7, Sat >= 7)

| ID | Desired Outcome | Imp | Sat | Job Step |
|----|----------------|-----|-----|----------|
| [id] | [outcome] | [imp] | [sat] | [step] |

## Opportunity Clusters

### Cluster 1: [Name]
- **Outcomes**: [ID-01, ID-02, ID-03, ...]
- **Combined Score**: [sum]
- **Job Steps Involved**: [which steps]
- **Theme**: [what these outcomes have in common]
- **What a solution must do**: [description in outcome terms, not feature terms]

### Cluster 2: [Name]
[repeat pattern]

### Cluster 3: [Name]
[repeat pattern]

[additional clusters as needed]

## Step-Level Analysis

| Job Step | Underserved | Table Stakes | Overserved | Opportunity Density |
|----------|-------------|-------------|------------|---------------------|
| 1. Define | [n] | [n] | [n] | [high/medium/low] |
| 2. Locate | [n] | [n] | [n] | [high/medium/low] |
| 3. Prepare | [n] | [n] | [n] | [high/medium/low] |
| 4. Confirm | [n] | [n] | [n] | [high/medium/low] |
| 5. Execute | [n] | [n] | [n] | [high/medium/low] |
| 6. Monitor | [n] | [n] | [n] | [high/medium/low] |
| 7. Modify | [n] | [n] | [n] | [high/medium/low] |
| 8. Conclude | [n] | [n] | [n] | [high/medium/low] |
| Consumption Chain | [n] | [n] | [n] | [high/medium/low] |

## Growth Strategy Recommendation

**Recommended Strategy**: [Differentiated / Dominant / Disruptive]

**Reasoning**: [3-5 sentences grounded in the scored data — which zones dominate, what the alternative landscape looks like, what the persona's willingness to pay/switch suggests]

**Implications for solution design:**
- **Must address** (table stakes): [list the table-stakes outcomes a product cannot skip]
- **Differentiate on** (top underserved clusters): [the clusters that create competitive advantage]
- **Simplify or skip** (overserved): [outcomes where current alternatives already over-deliver — do not invest here]
- **Expand into** (related jobs): [which related jobs from the job map align with the top opportunity clusters]

## Opportunity Brief

[A concise 5-8 sentence strategic summary answering: What are the biggest opportunities? What strategy should a product pursue? What does an MVP need? What should it NOT do? This paragraph is the bridge to solution ideation — it should be self-contained enough that someone could read only this and understand what to build toward.]

## Confidence & Limitations

- **Scoring method**: Expert surrogate (AI analysis of alternatives and persona), not user survey
- **Confidence level**: [Low / Medium / High] — based on how detailed the use case's alternatives and persona sections are
- **To validate**: [2-3 specific suggestions for real-world validation — e.g., "survey N users on the top 10 underserved outcomes" or "test whether [specific outcome] resonates in user interviews"]
- **Known blind spots**: [any areas where the use case lacked detail, making scoring speculative]
```

---

## Quality Checklist

Before finalizing, verify both artifacts:

**Job Map (`job-map.md`):**
- [ ] Core job is solution-agnostic, stable, right altitude, purely functional
- [ ] All 8 job map steps are addressed (even if some are thin)
- [ ] Every desired outcome follows the format: direction + metric + object of control + context
- [ ] No outcome contains a solution or feature reference
- [ ] No two outcomes are redundant
- [ ] Outcomes are grounded in the specific persona and context, not generic
- [ ] Related jobs are functional, not emotional or social
- [ ] Emotional/social jobs are separated from functional outcomes
- [ ] Every emotional and social job has a Core Drive mapping
- [ ] All IDs are sequential and unique
- [ ] Total desired outcomes are in the 40-80 range
- [ ] Consumption chain covers all 8 lifecycle stages

**Opportunity Scores (`opportunity-scores.md`):**
- [ ] Every desired outcome from the job map has been scored, including the consumption chain (CONS-*) outcomes — none skipped
- [ ] Every score has documented reasoning (no naked numbers)
- [ ] Importance distribution is realistic (not >30% at 9-10)
- [ ] Satisfaction scores reference specific alternatives
- [ ] Opportunity scores are calculated correctly: Imp + max(Imp - Sat, 0)
- [ ] Zone classifications are correct per the thresholds
- [ ] At least 2 opportunity clusters are identified with 3+ outcomes each
- [ ] Growth strategy recommendation references the scored data
- [ ] Table stakes are identified (products that ignore these will fail)
- [ ] Overserved outcomes are identified (products should not over-invest here)
- [ ] Confidence and limitations are honestly stated
- [ ] The opportunity brief is self-contained and actionable

## References

- For the full ODI methodology, job-map frameworks, and terminology (Phase 1), see `references/odi-framework-reference.md`.
- For the full opportunity algorithm, scoring guides, and growth strategy matrix (Phase 2), see `references/scoring-methodology.md`.
