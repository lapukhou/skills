---
name: opportunity-scorer
description: "Scores and prioritizes the desired outcomes in an EXISTING JTBD Job Map using the ODI Opportunity Algorithm (importance × satisfaction), producing a ranked opportunity landscape with underserved / overserved zones and a growth-strategy recommendation. This is the SECOND stage of the JTBD flow: input is job-map.md, output is opportunity-scores.md. Use when the user already has a job map or list of desired outcomes and wants to rank them, find the underserved or overserved ones, compute opportunity scores, locate the white space, or decide which outcomes to tackle first — e.g. 'score the outcomes in job-map.md', 'which outcomes are underserved', 'run the opportunity algorithm', 'where's the white space'. Triggers on 'opportunity score', 'importance vs satisfaction', 'underserved / overserved', 'opportunity landscape', 'prioritize outcomes'. Do NOT use this to create the job map from a use case (that's the jtbd-job-map skill — required first), to generate app concepts from the scores (app-concept-generator), or to run all three stages end-to-end (jtbd-pipeline). Not a generic product-backlog or RICE prioritizer."
---

# Opportunity Scorer

Score and prioritize desired outcomes from a JTBD Job Map using the ODI Opportunity Algorithm. This skill takes the structured output of the Job Map Generator (desired outcomes organized by job steps) and the original Use Case Map (alternatives, persona, problem context), then produces a quantified opportunity landscape that reveals exactly where to focus product efforts.

## Core Concept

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

## Analytical Approach: Expert Surrogate Scoring

In a full ODI engagement, importance and satisfaction scores come from surveying 180-3,000 users. This skill uses an **expert surrogate** approach instead: systematically estimating scores by analyzing the use case's alternatives, persona behavior, and problem context.

This is less precise than a real survey but radically better than unstructured intuition because:
1. Every outcome gets explicit, comparable scores (not "this feels important")
2. Scoring is grounded in specific alternative analysis (not abstract guessing)
3. The reasoning is documented and auditable

**Critical rule:** Always document the reasoning behind each score. A score without reasoning is a guess. A score with reasoning is a hypothesis that can be validated.

## Input

Two documents:
1. **job-map.md** — output of the JTBD Job Map Generator skill (core job, 8-step job map with desired outcomes, related jobs, emotional/social jobs, consumption chain)
2. **use-case.md** — the original Use Case Map (Problem, Persona, Alternatives, Why, Frequency, Strategic Notes)

Read both files completely before starting.

## Language

Conduct the entire workflow and produce all artifacts in English, regardless of the language the user writes in.

## Workflow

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

For every desired outcome in the job map, assign Importance (1-10) and Satisfaction (1-10) scores.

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

## Output Format

Produce an `opportunity-scores.md` file in the same folder as the source job map.

### Frontmatter

```yaml
---
id: "<same id as the source use case>"
source_use_case: "<path to use-case.md>"
source_job_map: "<path to job-map.md>"
core_job: "<core functional job from the job map>"
title: "Opportunity Scores — <use case title>"
tags: [opportunity-scores, odi]
---
```

### Document Structure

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

## Quality Checklist

Before finalizing, verify:

- [ ] Every desired outcome from the job map has been scored (none skipped)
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

## Reference

For the full ODI framework, opportunity algorithm, and growth strategy matrix details, see `references/scoring-methodology.md`.
