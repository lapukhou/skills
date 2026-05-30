# Confidence rubric — H / M / L

Confidence is the probability the hypothesis succeeds (i.e. moves the chosen metric in the predicted direction by something like the predicted size). Avoid false precision — pick a bucket, not a percentage to two decimals.

## Mapping

| Bucket | Probability | What it means |
|---|---|---|
| **Low** | 30% | New territory. Mechanism plausible but unproven for this product. Closest priors are weak or contradictory. |
| **Medium** | 50% | Adjacent precedent or solid first-principles logic. Some signal but you wouldn't bet your quarter on it. |
| **High** | 70% | Proven mechanic, on-pattern with recent wins. You'd be surprised if it didn't work. |

These map to round numbers on purpose — keep ROTI scores comparable across hypotheses scored by different people on different days.

## Anchors

### High (70%) — examples

- Same paywall mechanic that lifted conv 8% on the IQ funnel last quarter, now applied to the ADHD funnel.
- Reducing onboarding step count when the team has run 3 successful "shorter funnel" tests in a row.
- Adding social proof to a paywall when user research showed conversion blockers were trust-related.

### Medium (50%) — examples

- New copy framing that scored well in a short user-research pass but hasn't been A/B tested.
- A mechanic proven by a competitor (visible in their funnel) but novel for our product.
- An iteration on a previously-failed test, with a specific change-of-mechanism rationale.

### Low (30%) — examples

- Brand-new feature surface with no prior baseline.
- Hypothesis based on a single user complaint or anecdote.
- Borrowed pattern from a different vertical (e.g. fintech → cognitive games) where the user motivation may not transfer.

## Cross-check with impact

Be consistent across the impact and confidence numbers in a single score:

- If you used a **best-case** impact (top of the plausible range), drop confidence one bucket. The product of "5% lift with 70% confidence" is the same as "10% lift with 35% confidence" but reads more honestly the first way.
- If you used a **worst-case** impact (bottom of the plausible range), you can hold or raise confidence.
- Default to **expected-case** impact and the bucket that matches the prior-signal strength.

## "Be consistent" — what that means in practice

If you're scoring multiple hypotheses in one session, set the confidence bucket relative to the others, not in isolation:

- The strongest-signal hypothesis in the session anchors **high**.
- The weakest anchors **low**.
- Everything else falls between.

This produces a usable ranking. Calibration vs ground truth happens later, by checking actual test outcomes against the bucket assignments — see "improve ROTI accuracy" in the source framework.

## Edge cases

- **Hypothesis is "we should test what other people are testing"** (no clear mechanism) → confidence is **low**, regardless of how many competitors do it. Mimicry without mechanism is weak signal.
- **Strong qualitative signal, no quant precedent** → **medium** at most.
- **Recently-failed similar test, but with a substantive change** → **medium**. Don't reuse the prior failure as evidence either way without thinking through what changed.
