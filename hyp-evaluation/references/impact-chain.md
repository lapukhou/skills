# Impact chain — pricing the lift

The hardest part of ROTI for consumer subscription products is going from **"the test will lift metric X by Δpp"** to **"that's worth $Y a year"**. The chain math below handles it, anchored on Clever-specific baseline numbers.

## Conventions

- **Lift estimates are in absolute percentage points (pp)**, not relative %. For a 10% baseline, "+0.5pp" (= 10% → 10.5%) is the right framing. State the relative equivalent in parentheses for the reader's benefit (e.g. "+0.5pp = +5% relative") but the input to chain math and the formula is pp.
- **LTV is `pLTV @ 1-yr payback`** — predicted LTV per converted user within 12 months of conversion. We don't model lifetime past 1 year. Default $60 unless measured.
- **Web has a single plan on the paywall** ($0.99 trial → $8.99/wk) — no plan-mix complexity.
- **iOS shows multiple plans on the paywall**, but only **score the impact on the `weekly + 3-day trial` plan** ($7.99/wk). Other plans (annual, multi-month) are out of scope. Assume Clever's stated CR rates already reflect the weekly-plan cohort.

## The two value chains

The web and iOS funnels use different lifecycle terminology — match the metric language to the project.

### Web (Clever IQ funnel — `backlog_web`)

```
   visitors                                15,000 / day
      │  cr visitor > start quiz                 60%
      ▼
   quiz starters                            9,000 / day
      │  cr start quiz > paywall                ~33%      (= cr visitor > paywall ÷ cr visitor > start quiz)
      ▼
   paywall views                            3,000 / day
      │  cr paywall > initiate checkout         50%
      ▼
   checkout initiations                     1,500 / day
      │  cr initiate checkout > subscriber       5%
      ▼
   subscribers ($0.99 paid trial)              75 / day  ≈ 27,375 / yr
      │  cr subscriber > payer full       (week-1→week-2 retention proxy)
      ▼
   payers full ($8.99/wk first renewal)
      │  cr payer full > 2nd renewal      (subscription stickiness)
      ▼
   retained subscriber (LTV)
   ───────────────────────────────────
   cr subscriber > app installed:              70%   →   ~52 / day install Clever from web
```

### iOS app (Clever BT onboarding — `platform='ios'`)

```
   onboarding starts (≈ unique installs)   5,000 / day  ≈ 1.825M / yr
      │  cr start onboarding > paywall         80%
      ▼
   1st-paywall views                       4,000 / day  ≈ 1.46M / yr
      │  cr paywall > trial             (= 8%/80% = 10%)
      ▼
   trials started                            400 / day  ≈ 146,000 / yr
      │  cr trial > 1st purchase                30%
      ▼
   1st purchases ($7.99/wk first charge)     120 / day  ≈ 43,800 / yr
      │  cr 1st purchase > 2nd purchase   (week-1 retention)
      ▼
   ongoing weekly retention curve
      ▼
   retained subscriber (LTV)
```

## Pinning the metric

For every hypothesis, identify the **single edge** it most directly moves. Use these canonical metric names verbatim — they're what the projects' `CLAUDE.md` references and what the seeded `metric_options` table in Supabase accepts for the row's `platform`.

**Web (`platform='web'`):**
- `cr visitor > start quiz`
- `cr visitor > paywall`
- `cr visitor > subscriber`
- `cr start quiz > paywall`
- `cr start quiz > subscriber`
- `cr paywall > initiate checkout`
- `cr paywall > subscriber`
- `cr subscriber > payer full`
- `cr subscriber > upsell`
- `cr subscriber > app installed`
- `cr payer full > 2nd renewal`

**iOS (`platform='ios'`):**
- `cr start onboarding > trial`
- `cr start onboarding > 1st purchase`
- `cr start onboarding > paywall`
- `cr paywall > 1st purchase`
- `cr paywall > trial`
- `cr trial > 1st purchase`
- `cr trial > cancellation`
- `cr 1st purchase > 2nd purchase`
- `d1 retention premium`, `d1 retention freemium`
- `ad arpu`

If the hypothesis touches multiple edges, score the dominant one and mention the secondary in the output notes.

## Clever baseline numbers — use these as default priors

These are the current operating numbers for the live Clever funnels. Use them as the starting point for every score; only override if the user supplies fresher data.

### Web — IQ funnel

| Metric | Rate | Daily | Annual |
|---|---|---|---|
| Visitors (1st screen) | — | 15,000 | 5,475,000 |
| `cr visitor > start quiz` | 60% | 9,000 | 3,285,000 |
| `cr visitor > paywall` | 20% | 3,000 | 1,095,000 |
| `cr paywall > initiate checkout` | 50% | 1,500 | 547,500 |
| `cr initiate checkout > subscriber` | 5% | 75 | 27,375 |
| `cr paywall > subscriber` (derived) | 2.5% | — | — |
| `cr visitor > subscriber` (derived) | 0.5% | — | — |
| `cr subscriber > app installed` | 70% | 52.5 | 19,162 |

Pricing: $0.99 paid trial → $8.99 / week. The $0.99 charge fires at "subscriber" event.

### iOS — BT onboarding (Brain Training)

| Metric | Rate | Daily | Annual |
|---|---|---|---|
| Onboarding starts (≈ unique installs) | — | 5,000 | 1,825,000 |
| `cr start onboarding > paywall` (1st onboarding paywall) | 80% | 4,000 | 1,460,000 |
| `cr start onboarding > trial` | 8% | 400 | 146,000 |
| `cr trial > 1st purchase` | 30% | 120 | 43,800 |
| `cr paywall > trial` (derived) | 10% | — | — |
| `cr paywall > 1st purchase` (derived) | 3% | — | — |
| `cr start onboarding > 1st purchase` (derived) | 2.4% | — | — |

Pricing: 3-day free trial → $7.99 / week. First charge is at trial end (no upfront $).

### pLTV @ 1-yr payback — defaults until measured

Neither project has a measured pLTV in CLAUDE.md, so these are flagged priors. **pLTV is the single biggest swing factor in any score** — call out which assumption you used.

| Channel | Default pLTV @ 1-yr | Rationale |
|---|---|---|
| Web (IQ) | **$60** | $0.99 trial + ~6.5 weekly renewals × $8.99, capped at 12 months of payback |
| iOS (BT, weekly+trial plan only) | **$60** | ~7.5 weekly renewals × $7.99, capped at 12 months |

Sensitivity test: if true pLTV is $30 → ROTI halves; if $120 → ROTI doubles. Always show this sensitivity in the output so the user can correct it.

## Chain math templates (in absolute pp)

### Template A — paywall-edge web lift (e.g. lifting `cr paywall > initiate checkout`)

```
Baseline paywall views/yr      = 1,095,000
Baseline cr paywall > checkout = 50%
Downstream cr checkout > sub   = 5%
pLTV @ 1-yr                    = $60 (prior)
Discount factor                = 0.95 (mid-funnel)

Estimated lift = +2.5pp on cr paywall > checkout (50% → 52.5%; = +5% relative)

extra checkout inits / yr  = 1,095,000 × 0.025                = 27,375
extra subscribers / yr     = 27,375 × 0.05                    =  1,369
$ value                    = 1,369 × $60 × 0.95              ≈ $78,000
```

### Template B — top-of-funnel web lift (e.g. lifting `cr visitor > start quiz`)

A lift here multiplies *everything* downstream, but only if downstream rates hold. Top-of-funnel lifts get larger discounts (0.7–0.85) because they pull in lower-intent users.

```
Baseline visitors/yr           = 5,475,000
Baseline cr visitor > start    = 60%
Downstream cr start > sub      = 0.5%/60% = 0.83%
pLTV @ 1-yr                    = $60 (prior)
Discount factor                = 0.80 (top-of-funnel — quality hit)

Estimated lift = +3pp on cr visitor > start (60% → 63%; = +5% relative)

extra quiz starts / yr   = 5,475,000 × 0.03                   = 164,250
extra subscribers / yr   = 164,250 × 0.0083                   = ~1,365
$ value                  = 1,365 × $60 × 0.80                ≈ $65,500
```

Note the discount factor cuts the top-of-funnel score by ~16% vs. the same number of subs at the paywall edge.

### Template C — iOS paywall lift (e.g. lifting `cr paywall > trial`, weekly plan only)

```
Baseline 1st paywall views/yr  = 1,460,000
Baseline cr paywall > trial    = 10%   (weekly+3-day-trial plan only)
Downstream cr trial > paid     = 30%
pLTV @ 1-yr                    = $60 (prior)
Discount factor                = 0.90 (paywall view — already self-selected)

Estimated lift = +0.5pp on cr paywall > trial (10% → 10.5%; = +5% relative)

extra trials / yr        = 1,460,000 × 0.005                  = 7,300
extra paid users / yr    = 7,300 × 0.30                       = 2,190
$ value                  = 2,190 × $60 × 0.90                ≈ $118,000
```

### Template D — iOS retention lift (e.g. lifting `cr 1st purchase > 2nd purchase`)

Retention edges get **discount = 1.0** — these are real existing customers, full-value.

```
Baseline 1st purchases / yr    = 43,800   (weekly+3-day-trial plan only)
Baseline cr 1→2                = 60% (typical week-1 retention; ask user to confirm)
pLTV uplift per saved 2nd-payer = $40 (prior — the marginal week-2-and-beyond pLTV @ 1-yr)
Discount                        = 1.0

Estimated lift = +3pp on cr 1→2 (60% → 63%; = +5% relative)

extra 2nd purchases / yr = 43,800 × 0.03                      = 1,314
$ value                  = 1,314 × $40 × 1.0                 ≈ $52,500
```

## Discount factor by funnel position

| Position | Channel | Typical discount |
|---|---|---|
| Visitor → start quiz / install | both | 0.7–0.85 |
| Start → paywall | both | 0.85–0.95 |
| Paywall → checkout / trial | both | 0.9–1.0 |
| Trial → paid / checkout → subscriber | both | 0.9–1.0 |
| Retention edges (1→2, payer full → 2nd renewal) | both | 1.0 |

## Multi-metric hypotheses

Sometimes a change moves several edges. Two options:

1. **Score the dominant edge**, mention the secondary in notes. Default — cleaner.
2. **Sum the chain math** for both edges. More accurate but easier to double-count — only do this if you can clearly separate the mechanisms.

Surface the choice in the output so the user can ask for option 2 if they want.
