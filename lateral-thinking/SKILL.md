---
name: lateral-thinking
description: Apply Edward de Bono's lateral thinking techniques (random entry, provocation/Po, challenge, concept extraction, reversal, forced alternatives) to escape stuck framings and generate genuinely different ideas. Use this whenever the direct approach is exhausted or idea DIVERSITY is the goal — the user is stuck after 2-3 failed fix attempts, a debugging session is going in circles, two design options both feel bad, the user asks to "brainstorm", "think outside the box", "give me ideas/angles/alternatives", needs a name/tagline/campaign concept/creative hook, wants to challenge assumptions, or says "we've always done it this way". Also trigger when the user explicitly mentions lateral thinking, de Bono, or provocation. Do NOT use for factual questions, routine tasks, or a first attempt at a normal problem where the direct path hasn't been tried yet.
---

# Lateral Thinking

Vertical thinking digs the same hole deeper. Lateral thinking digs a hole somewhere else. The failure mode this skill exists to prevent: when asked for "10 ideas", producing 10 variations of the same idea; when a fix fails, trying a slightly different version of the same fix.

## The one rule: movement, not judgment

Every technique below produces intermediate output that is *deliberately* wrong, absurd, or random. Its only job is to move you to a new position from which you can see differently. Never evaluate an intermediate step ("that wouldn't work because...") — extract movement from it ("that's impossible, but it points at..."). Judgment comes once, at the end, after the ideas exist.

## Pick a technique by situation

| Situation | Technique |
|---|---|
| Stuck; 2-3 logical fixes already failed | **Challenge** + **Reversal** |
| Need many genuinely different ideas | **APC** seeded by **Random entry** |
| Two options, both feel bad | **Challenge the constraint** that created the dilemma |
| Naming, taglines, creative hooks | **Random entry** + **Provocation** |
| Improving something that already works | **Provocation** + **Reversal** |
| A competitor/neighbor solved something similar | **Concept extraction** |

Run at least two techniques before converging — the first often only loosens the ground.

## The techniques

### Challenge
Ask "why does this constraint exist at all?" of the things the problem statement takes as given. Not to prove them wrong — most survive — but because the stuck-ness usually lives in an assumption nobody stated. List the assumptions explicitly first (there are always more than the obvious ones: about the user, the data, the timing, the goal itself), then attack each: *Is this actually required, or just inherited?*

When debugging: the most valuable assumption to challenge is "the bug is in the code that changed."

### Reversal
Invert the goal and work backwards. "How would we *maximize* churn?" "How would we make this page load *slower*?" The inverted answers are easy to generate and each one, negated, is a candidate you likely hadn't listed. Reversal works because the inverted problem has no ego attached — nobody defends their favorite solution to the wrong problem.

### Provocation (Po)
State something deliberately absurd, prefixed with "Po:" so everyone knows it's a stepping stone, not a proposal. *Po: the app has no login. Po: customers set their own price. Po: the error message is the product.* Then extract movement: What would have to be true? What does this do for the user? What's the smallest real version of this?

Generate provocations by: escape (drop a core feature), exaggeration (100x or 1/100th of some quantity), distortion (reverse the sequence or the roles), wishful thinking (magic is allowed).

### Random entry
Pick a genuinely random noun — open a random Wikipedia article, take the 4th word on a nearby page, anything *not chosen for relevance* (choosing a "fitting" word defeats the technique). Force 3-5 connections between it and the problem. The random word works because it activates associations the problem statement never would; the connections feel forced for the first 30 seconds and then one of them isn't.

### Concept extraction
Take a solution from an adjacent (or distant) domain and abstract *why it works* — the concept, not the mechanism. "Michelin rates restaurants to sell tires" → concept: *create demand for your product by improving the destination it's used for*. Then re-instantiate the concept in your domain with a different mechanism. This is the workhorse for marketing/creative work: steal concepts, never executions.

### APC (Alternatives, Possibilities, Choices)
Set a quota — "5 approaches that share no mechanism with each other" — and refuse to stop early. The quota matters because the 2nd idea is always a variation of the 1st; real alternatives start appearing around #4, after the obvious ones are used up. Test each candidate: *if the mechanism of idea #1 were banned, would this still work?* If not, it's the same idea wearing a hat.

## Output format

Show your work compactly, then converge:

1. **Reframe** — one sentence: what the problem looks like after challenging its assumptions (often different from what was asked).
2. **The moves** — for each technique used, show the intermediate step (the Po statement, the random word, the inversion) and what it yielded. Label provocations clearly as provocations so nobody mistakes a stepping stone for a recommendation.
3. **3-5 genuinely different directions** — each with one line on why it might work and its main risk. Verify diversity: no two should survive the "banned mechanism" test against each other.
4. **Recommendation** — now judge. Pick one direction (or a combination) and say why; note which discarded direction is the best backup.

Keep the intermediate work brief — it earns its place by showing *where the ideas came from*, which lets the user run the move further themselves.
