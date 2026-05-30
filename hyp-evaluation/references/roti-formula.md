# ROTI formula reference

## Formula

```
        % change in metric  ×  annualised $ value  ×  discount  ×  probability of success
ROTI = ────────────────────────────────────────────────────────────────────────────────────
                    engineering weeks + design weeks + weeks to get results
```

Result in **$ / week of time invested**.

## Why ROTI, not ROI

Standard ROI = monetary return / monetary cost. For experimentation, the dominating cost is **time**, not money:

- A test that locks an A/B slot for 8 weeks blocks every other test in that surface.
- Learning latency compounds — earlier wins inform later tests.
- Engineering / design hours have a fixed weekly throughput; "more dollars" can't buy more weeks.

So we denominate by weeks of time invested, and the score is itself a weekly burn rate the team should beat.

## The four numerator components

### 1. % change in outcome metric (relative)

The expected relative lift in the chosen metric if the test wins. Anchor on:

- **Historical**: what have similar tests in this area moved the metric by? If past tests in the same surface yielded 0–3%, claiming +15% needs a story.
- **External**: industry benchmarks, competitor evidence, public case studies.
- **Common sense**: colour change ≠ rewrite of the value prop ≠ adding a new payment method. The size of the lift should match the size of the change.

Choose a scenario (best/worst/expected) and **be consistent across all hypotheses you score in the same session**. If you use best-case here, drop confidence below.

### 2. Annualised $ value of the outcome metric

This is what couples a percent to dollars. Compute it from the metric's place in the value chain — see `impact-chain.md`. Examples:

- For `cr paywall > 1st purchase`: paywall views × baseline conversion × 1st-purchase price + downstream LTV from the new paid users.
- For `cr trial > 1st purchase`: trial starters × current conversion × LTV per converted user.
- For `cr 1st purchase > 2nd purchase`: 1st-purchase volume × current renewal × LTV uplift from the extra renewal.

Always annualise — even if the test runs for 2 weeks, the value of a permanent metric improvement runs for the year.

### 3. Discount factor (0 < d ≤ 1)

Acknowledges that incremental users / events from a lift may be lower quality than the baseline:

- **Top-of-funnel lifts** (acquisition, paywall views): often 0.7–0.9 — new users are at the periphery of the target.
- **Mid-funnel lifts** (paywall → trial, trial → paid): usually 0.85–1.0.
- **Retention lifts** (renewal): usually 1.0 — saving an existing user is full-quality value.

Pick a number, name the reason in the output. Don't leave it implicit.

### 4. Probability of success (confidence)

H/M/L mapped to 30/50/70%. See `confidence-rubric.md`. Avoid false precision (52% vs 61%).

## The three denominator components

All in **weeks**.

- **Engineering weeks** — to build the variant.
- **Design weeks** — to spec the variant.
- **Weeks to get results** — `samples_required / net_traffic_per_week`. The most-fudged number; see `effort-priors.md`.

For iOS: add App Store review time to the path-to-launch portion of the calendar — it doesn't add to engineering or design hours, but it pushes out when results-collection starts. If review pushes the test across a release window or freeze, factor that in too.

## Common pitfalls

1. **Gross traffic instead of net.** Net excludes mobile-only-vs-desktop-test, GDPR-no-tracking, users in other live tests, weekend traffic for transactional businesses, etc. Real tests run 2–4× longer than gross-traffic estimates predict.
2. **Mixed scenarios.** Best-case impact + best-case confidence double-counts optimism.
3. **Fake precision.** "I'm 73% confident this will lift trial-to-paid by 4.2%" — the framework collapses ranges, don't pretend otherwise.
4. **Skipping the discount factor.** Top-of-funnel lifts almost always deserve a discount; not applying one inflates ROTI.
5. **Annualising wrong.** A weekly subscription pays out 52× a year × retention curve, not 1×.
6. **Mixing units.** Effort in weeks; value in $; impact as a fraction (0.05, not 5).

## Worked example — Malwarebytes simplify pricing page

```
Impact:     5% lift on new paid users
Value:      $1.14M (2k new paid/mo × $570/yr LTV)
Discount:   90% (slight skew toward lower price tier)
Confidence: 80% (part of a winning conversion-flow series)
Effort:     1 wk eng + 1 wk design + 3 wks results = 5 wks
            (sample size 1,364 ÷ net traffic 60/day = ~23 days)

ROTI = 0.05 × 1,140,000 × 0.9 × 0.8 / 5
     = 41,040 / 5
     ≈ $8,208 / wk
```

Compared to alternates at $4K/wk and $6K/wk → simplify-pricing-page runs first.

## When ROTI is the wrong tool

ROTI assumes a quantifiable A/B test with a $-denominated outcome. Skip the score for:

- Pure usability / preference tests (qualitative outcome).
- Brand / positioning work (value horizon mismatched).
- Compliance / legal / accessibility (mandatory; doesn't compete on ROTI).
- Tests whose primary outcome is learning rather than lift.

In these cases, return a short "ROTI not applicable, here's the right framing" instead of a number.
