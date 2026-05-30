# Effort priors — web vs iOS

When the user doesn't give specific effort numbers, fall back on these defaults. **Always flag them as priors in the output** so the user can correct them.

## Team context (load-bearing — read first)

The Clever team that ships these tests is **1 engineer + 1 designer**, fast-shipping. Don't anchor to "1 week of engineering means a senior team" — for this team, "1 week of engineering" already means a substantive multi-screen change. Priors below are calibrated in **days**, then converted to weeks for the ROTI denominator (1 wk = 5 working days).

The implication: most copy/config/storybook-reuse changes land at 0.5–1 dev-day + 0.5–1 design-day. A "Low" effort hypothesis on this team is a fraction of a week, not a whole week.

## Web (Clever web funnels — `backlog_web`)

The Clever web funnels are built on the **web2wave funnel builder** with custom HTML/CSS/JS components. A reusable component library lives at:

```
/Users/macbook/Documents/repo/projects/storybook-clever-web/stories/
```

### web2wave docs — default technical reference for web

For any web hypothesis whose mechanism depends on web2wave platform capability (branching logic, custom variables, component embedding, redirects, integrations, A/B infra), use the **web2wave docs sitemap** as the default reference: `https://docs.web2wave.com/sitemap.xml`. WebFetch the sitemap, pick the relevant page (e.g. variables, branching, integrations), and verify the mechanism is supported before sizing engineering. If the docs show the mechanism is platform-supported, the eng estimate stays in the "config / storybook reuse" bucket; if the docs show it isn't (or is undocumented), bump engineering one bucket and call out the platform-risk in the output.

Skip the docs check for hypotheses that are pure copy / styling / asset swaps — the answer won't change the score.

**Don't reach for the Xcode MCP on a web row by default.** It only enters the picture for the cross-channel case below.

### Cross-channel: web row whose mechanism is iOS-side

Sometimes a `backlog_web` row covers the **app experience that runs after the web userflow** (e.g. "user pays on web → installs the iOS app → first launch shows X"). The row stays in `backlog_web` because the funnel originates on web, but the technical risk lives on iOS.

For that case, also consult the **Xcode MCP `DocumentationSearch`** (Apple HIG / API checks — see iOS section below) in addition to web2wave docs. Note both reference checks in the output. Effort sizing then mixes web (web2wave / storybook) + iOS (App Store review, native-build day) components.

### Component library — check before estimating eng

Before sizing engineering effort for any web hypothesis, check whether the change can reuse one of these existing components — if yes, **engineering effort drops by 0.5–1 wk** because there's no new component to build, just a configuration / instance:

`AccordionFAQ`, `AnchorScrollButton`, `Authority`, `AuthorityStack`, `BenefitsList`, `Carousel`, `ChipsStack`, `ComparisonCard` (+`Short`), `CustomCallout`, `Divider`, `ExpertRecommendation`, `Facts`, `ProgressChart`, `ProgressList`, `ReviewCard` (+`Verified`), `Score`, `StoreRatings`, `TimerSticky`.

(List the library quickly with `ls /Users/macbook/Documents/repo/projects/storybook-clever-web/stories/` if you suspect a fitter component exists than what's in this list.)

### Web effort ranges (in days; 1 wk = 5 working days)

| Component | Low | Medium | High |
|---|---|---|---|
| Engineering | **0.5–1 day** (copy / CSS / storybook component reuse) = 0.1–0.2 wk | **2–3 days** (new screen, new component) = 0.4–0.6 wk | **5–10 days** (new flow, A/B infra changes) = 1–2 wks |
| Design | **0–1 day** (copy variant or reused component) = 0–0.2 wk | **2 days** (single new screen) = 0.4 wk | **5–7 days** (multi-screen flow) = 1–1.5 wks |
| Time to results | 1–2 wks (paywall — 3k views/day, ~21k/wk gross) | 2–4 wks (subscriber — 75/day, ~525/wk → many weeks for low-rate metrics) | 4–8 wks (deep funnel like `cr payer full > 2nd renewal`) |
| **Total typical** | **1–2.5 wks** | **2.5–5 wks** | **6–12 wks** |

**Time-to-results is overwhelmingly the dominant component on web** for this team — engineering and design are 1–3 days, but reaching sample size on lower-volume metrics (subscribers, payer-full) takes weeks. **Don't pad eng/design to fill the calendar; the test runs in parallel with other work.**

## iOS app (Clever app — `backlog_app`)

App Store review, app release cycles, Swift codebase, harder hot-fixes.

### Xcode MCP: DocumentationSearch-only — default for `backlog_app` rows

The Xcode MCP exposes many tools (`BuildProject`, `XcodeRead`, `XcodeGrep`, `RunAllTests`, etc.) but **the Clever app codebase is not accessible via MCP** — those tools don't apply here. Only use `mcp__xcode__DocumentationSearch`.

This is the **default technical reference for `backlog_app` rows**. Don't reach for it on a `backlog_web` row unless the row covers the post-web app experience (the cross-channel case described in the Web section above).

Use `DocumentationSearch` as a **technical-risk sanity check**, not a sizing tool. It's worth a quick query when the hypothesis depends on:

- A specific iOS API or framework whose availability/deprecation matters (e.g. "is `VideoPlayer` stable on iOS 17+?", "what replaced `UIDocumentInteractionController`?").
- An Apple HIG or App Review guideline that could block the variant (e.g. "does Apple allow timed forced delays in onboarding?", "what's the policy on personalised animations claiming to 'analyse' users?").
- A SwiftUI vs UIKit choice that materially affects the eng estimate.

Skip it for hypotheses that are pure config / copy / UI-recolour — the answer won't change the score.

If `DocumentationSearch` finds something that meaningfully shifts the estimate (e.g. an API is deprecated and replacement requires a refactor), bump engineering one bucket on the table below and **say in the output** what the doc returned and how it changed your estimate. If it returns nothing material, don't mention it — keep the output focused.

If the Xcode MCP isn't connected at all, just fall back to priors silently. Don't surface a connection-status message — it's noise on most scores.

### iOS effort ranges (in days; 1 wk = 5 working days)

| Component | Low | Medium | High |
|---|---|---|---|
| Engineering | **2 days** (config / copy / remote-config gated, no native build) = 0.4 wk | **4–6 days** (new screen / flow change) = 0.8–1.2 wks | **10–15 days** (new feature surface, e.g. new game type) = 2–3 wks |
| Design | **1 day** (single screen, existing component reuse) = 0.2 wk | **2–3 days** (new screen) = 0.4–0.6 wk | **5–10 days** (new feature flow) = 1–2 wks |
| App Store review | **2 days** default (use this unless told otherwise) — can spike to 1 wk if rejected | same | same |
| Time to results | 2–3 wks (onboarding paywall — 4k views/day, ~28k/wk) | 3–5 wks (trial → paid: 400 trials/day, ~2.8k/wk) | 6–10 wks (deep funnel like `cr 1st purchase > 2nd purchase`, retention) |
| **Total typical** | **2.5–4 wks** | **4–6.5 wks** | **8–15 wks** |

Notes:

- **Server-side gated tests** can sometimes skip App Store review if the variant is just a remote config flip — engineering may be higher upfront but the slot is reusable for fast iteration.
- **Onboarding tests** have the highest volume and shortest time-to-results on iOS — `cr start onboarding > paywall` reaches sample fast at 4k/day.
- **Retention tests** are slow — the metric itself takes ~1–4 weeks to materialise per user, on top of the sample-size wait.
- **Release windows / freezes** can stall a launch — if the user has mentioned a freeze, factor it in.

## Time-to-results — the math

```
weeks_to_results = samples_required_per_variation × num_variations / net_weekly_traffic
```

### Sample-size cheat sheet (α=0.05, power=0.8, two-sided; absolute pp MDE)

Use absolute percentage-point MDE (e.g. "+0.5pp" not "+5% relative"). Approximation: `n ≈ 16 × p(1-p) / Δ²` per variation.

| Baseline (p) | MDE +0.5pp | MDE +1pp | MDE +2pp |
|---|---|---|---|
| 5% | ~30,000 | ~7,600 | ~1,900 |
| 10% | ~57,000 | ~14,000 | ~3,600 |
| 20% | ~102,000 | ~25,000 | ~6,400 |
| 30% | ~134,000 | ~33,000 | ~8,400 |
| 50% | ~160,000 | ~40,000 | ~10,000 |
| 80% | ~102,000 | ~25,000 | ~6,400 |

For low-rate edges (5–10%), even +0.5pp MDE needs tens of thousands per variation — meaning multi-week tests on most surfaces. For high-rate edges (50%+), 1–2pp tests fit in <2 weeks.

### Net traffic — Clever priors

Use these unless the user gives specific numbers. **Net = gross minus ineligible traffic** (mobile-only excluded from desktop tests, GDPR-no-tracking, users in other live tests, weekend dips, etc).

| Surface | Channel | Gross/wk | Net/wk (~70% of gross) |
|---|---|---|---|
| Visitor / 1st screen | web | ~105,000 | ~73,000 |
| Quiz start | web | ~63,000 | ~44,000 |
| Paywall view | web | ~21,000 | ~15,000 |
| Checkout init | web | ~10,500 | ~7,400 |
| Subscriber | web | ~525 | ~370 |
| Onboarding start (install) | iOS | ~35,000 | ~28,000 |
| 1st paywall view | iOS | ~28,000 | ~22,000 |
| Trial start | iOS | ~2,800 | ~2,200 |
| 1st purchase | iOS | ~840 | ~660 |

Worked example — web hypothesis on `cr paywall > initiate checkout`, baseline 50%, MDE **+2.5pp** (= +5% relative), 2 variations:

```
samples_required ≈ 16 × 0.5 × 0.5 / 0.025² × 2 variations  = 12,800
net traffic                                                 = 15,000 / wk paywall views
time to results                                             ≈ 0.85 wks
```

So sample-size reaches in <1 week — bump to 2 weeks anyway for day-of-week coverage. **For high-volume / high-baseline metrics on web and iOS, time-to-results is rarely the constraint.** It dominates only when the metric is far down the funnel (`cr subscriber > 2nd renewal`, `cr 1st purchase > 2nd purchase`) or when the baseline is low (5–10%) and you're chasing a small absolute lift.

## Sequential vs simultaneous testing

If the hypothesis includes "test these two variants" — note that:

- **Sequential A/B then A/C**: more total samples, but earlier learning, more flexibility. Default.
- **Simultaneous A/B/C**: fewer total samples (shared control), but no early stop, no inter-variant learning.

For ROTI: sequential takes longer in the denominator but produces a higher "expected" score on iteration 2 because variant-2 learns from variant-1. If the user explicitly wants simultaneous, score with combined effort.
