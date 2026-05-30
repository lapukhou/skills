---
name: hyp-evaluation
description: Score a product growth hypothesis (or a backlog of them) using the ROTI framework — Return On Time Invested = (impact × confidence) / effort, expressed in $/week. Walks the consumer-subscription value chain (start onboarding → paywall → trial → 1st purchase → retention) so the % change is correctly priced for whichever metric the hypothesis moves. Use this skill whenever the user wants to score, evaluate, prioritise, rank, compare, sort, decide between, or pick the next test from a list of hypotheses or product ideas — even when they don't say "ROTI". Triggers on phrases like "is this worth running", "what should we ship next", "score this idea", "ROTI this", "prioritise these rows", "which test should we run first", "rank the backlog". Designed for the Clever web-funnel backlog and the Clever iOS app backlog (unified Supabase table `public.hypotheses`, project `qqhxlxnqwrtetjljamsx`, discriminated by `platform` = `web` | `ios`); writes scores back to Supabase when the user references a row UUID or asks to update the table.
---

# Hypothesis evaluation (ROTI)

Score product growth hypotheses for consumer subscription products. Output is a ROTI value in **$ per week of time invested**, comparable across hypotheses and across the two Clever backlogs (web funnels and iOS app).

## The formula

```
        % change in metric × annualised $ value × discount   ×   probability of success
ROTI = ──────────────────────────────────────────────────────────────────────────────────
                    engineering weeks + design weeks + weeks to get results
```

ROTI, not ROI: time — not money — is the binding constraint on a backlog. Two hypotheses with the same expected $ value have very different real value if one takes 1 week and the other 12.

## Three input modes

Pick the one the user is asking for:

1. **Inline hypothesis.** User describes an idea in chat ("score this: replace the pricing page hero with a single-plan layout").
2. **Supabase row by UUID.** User refers to a specific row (a bare UUID, or "score this row: <uuid>"). Pull the row via the Supabase MCP: `select * from public.hypotheses where id = '<uuid>'`.
3. **Batch.** User wants several rows scored ("score every `idea`/`sized idea` in the brain-iq funnel"). Pull a filtered list (e.g. `where platform='web' and funnel='iq' and status in ('idea','sized idea')`), score each, return a sorted table.

For modes 2 and 3, also write the result back to Supabase — see "Writing to Supabase" below.

## Workflow

### 1. Identify the channel

Look at the funnel / surface / source. A hypothesis is one of:

- **Web** — `platform='web'` in `public.hypotheses`. Funnels: `iq` ($0.99 trial → $8.99/wk), `adhd`, `dementia`. Surfaces: `welcome`, `quiz`, `storytelling`, `paywall`, `checkout`, `upsell-page`, `download-page`, `loader`, `email-submitting`, `funnel`. Stack: **web2wave funnel builder** with custom HTML/CSS/JS components — a reusable storybook lives at `/Users/macbook/Documents/repo/projects/storybook-clever-web/stories/`; if the hypothesis can reuse one of those components, engineering effort drops materially. **Default technical reference for web hypotheses: web2wave docs sitemap** — `https://docs.web2wave.com/sitemap.xml` (use WebFetch to pull the relevant page when sizing a mechanism that depends on web2wave capability — e.g. branching logic, custom variables, embedded components, integrations).
- **iOS app** — `platform='ios'` in `public.hypotheses`. Funnels: `brain-training` (3-day free trial → $7.99/wk), `adhd`, `dementia`. Surfaces: `onboarding-*`, `holder-paywall`, `post-onboarding`, `games`, `marathon`, `tests`, `brain`, `settings`, `inner-offers`. **Multiple plans show on the iOS paywall, but only score the impact on the `weekly + 3-day trial` plan** (the default $7.99/wk plan). Other plans (annual, multi-month) are out of scope for ROTI sizing — assume the user's CR rates already reflect the weekly-only cohort. **Default technical reference for iOS hypotheses: Xcode MCP `DocumentationSearch`** — Apple HIG / API availability / deprecation checks. Don't use any other Xcode MCP tool (the Clever app codebase isn't accessible via MCP).

**Cross-channel case:** sometimes a `platform='web'` hypothesis covers the **app experience that follows the web userflow** (e.g. "after web payment, the iOS app first-launch screen shows X"). In that case the row stays `platform='web'` but the technical risk is iOS-side — use **Xcode MCP `DocumentationSearch`** for that part of the sizing, in addition to web2wave docs for the web side. Note both reference checks in the output.

Channel matters a lot — **effort priors differ** (web has no App Store review; iOS does, plus app release cycles). See `references/effort-priors.md`.

If channel is genuinely ambiguous from the input, ask one clarifying question. Don't guess.

**Product context (optional, for iOS effort sizing):** every hypothesis row has a `product_id` → `public.products`. When you need current App Store / Play metadata (rating, recent revenue, monetization mix) to anchor an effort or impact estimate, pull the store IDs from the products row — `select apple_app_id, google_bundle_id from public.products where id = '<product_id>'` — and invoke the `app-intelligence` skill for fresh numbers. Don't expect metadata to be cached in the DB; the products table only stores the store-ID pointers.

### 1b. Clever baseline numbers (use as default priors)

Use these unless the user gives fresher numbers. Full chain math + LTV defaults are in `references/impact-chain.md` — load it for any non-trivial scoring.

- **Web (IQ funnel, single plan on paywall):** 15k visitors/day → 60% start quiz → 20% paywall → 50% initiate checkout → 5% subscriber ($0.99 trial → $8.99/wk) → 70% app installed. ~75 subscribers/day, ~27,375/yr.
- **iOS (BT onboarding, weekly+trial plan only):** ~5k installs/day → 80% see paywall → 8% start trial → 30% trial→paid. ~120 paying/day, ~43,800/yr.
- **pLTV default (both channels):** **$60 predicted LTV @ 1-year payback** — flagged prior. ROTI scales linearly. Always show pLTV sensitivity in the output.

The team uses **predicted LTV with a 1-year payback period** (pLTV) — i.e. expected $ recouped from a converted user within their first 12 months. Use that horizon when sizing impact; don't model lifetime past 1 year.

### 2. Walk the impact chain

The biggest ROTI errors come from valuing a `cr trial > 1st purchase` lift the same as a `cr start onboarding > paywall` lift. Different points in the funnel, different downstream multipliers.

Read `references/impact-chain.md` for the chain math and per-metric $ value lookup. The compressed version:

- Pin the hypothesis to **exactly one canonical metric** from the relevant project's `CLAUDE.md` (e.g. `cr paywall > 1st purchase`).
- Estimate the **absolute lift in percentage points** (pp) if the test wins. **Use absolute pp, not relative %** — for a 10% baseline, "+0.5pp" (= 10 → 10.5%) is the right framing. Relative % is misleading because the same "+5% relative" means different things at different baselines. State both for the reader's benefit (e.g. "+0.5pp = +5% relative") but the input to the formula is pp.
- Anchor the lift estimate on (a) historical lifts in the same area, (b) external benchmarks, (c) common sense — colour swap ≠ flow rewrite.
- Compute the **annualised $ value** of moving that metric by the estimated pp. Chain math: `extra_users/yr = volume × delta_pp × downstream_factors × pLTV`.
- Apply a **discount factor** if the lift likely brings lower-quality users (top-of-funnel changes usually deserve 0.7–0.9; bottom-of-funnel rarely need a discount).

### 3. Estimate confidence (H / M / L)

Avoid false precision (52% vs 61% is meaningless). Use the H/M/L scale, then map:

- **High → 70%** — proven mechanic, on-pattern with prior wins.
- **Medium → 50%** — adjacent precedent or solid logic, novel for this product.
- **Low → 30%** — exploratory, weak prior signal.

Cross-check with impact: if you used a best-case impact, drop confidence one bucket. If worst-case, you can hold or raise. Anchors and examples in `references/confidence-rubric.md`.

### 4. Estimate effort (in weeks)

Three components, all in the same unit:

- **Engineering weeks** — channel-dependent. **Team velocity context (load-bearing): the Clever team is 1 engineer + 1 designer, fast-shipping. Most copy / config / storybook-reuse changes land at 0.5–2 dev-days. Don't pad eng/design to fill the calendar; the test runs in parallel with other work and time-to-results is the real denominator on most hypotheses.** Use the **default technical reference per channel** before sizing: for **iOS** rows in `backlog_app`, the Xcode MCP's `DocumentationSearch` tool (Apple HIG / API availability / deprecation — sanity check, not a sizing tool); for **web** rows in `backlog_web`, the web2wave docs sitemap at `https://docs.web2wave.com/sitemap.xml` (mechanism feasibility — branching, variables, integrations) plus the storybook (`/Users/macbook/Documents/repo/projects/storybook-clever-web/stories/`) for component reuse. **Don't load the Xcode MCP for web rows by default** — only use it when a `backlog_web` hypothesis explicitly covers the post-web app experience (the cross-channel case from step 1).
- **Design weeks** — H/M/L ease scale + channel priors.
- **Weeks to get results** — `samples_required / net_traffic_per_week`. **Use net traffic, not gross.** Net excludes ineligible users (mobile-only excluded from desktop tests, GDPR-no-tracking, users in other live tests, weekend traffic for transactional businesses, etc.). Gross-traffic estimates are the most common reason real tests run 2–4× longer than predicted. For iOS, also add **App Store review time** to the path-to-launch (typically 1–3 days in 2026, but it can spike).

`references/effort-priors.md` has the full ranges, the storybook component list, the Xcode-MCP fallback message, and a sample-size cheat sheet sized to Clever's actual traffic. Use those defaults when the user hasn't supplied specifics, and **flag every prior in the output** so the user can correct it.

### 5. Compute the score

Run the bundled script — doing the math by hand invites decimal arithmetic errors. Two input modes:

**Mode A (preferred — pp + chain inputs):**
```bash
python /Users/macbook/.claude/skills/hyp-evaluation/scripts/compute_roti.py \
  --delta-pp 0.005 \
  --baseline-rate 0.10 \
  --volume 1460000 \
  --downstream 0.30 \
  --pltv 60 \
  --discount 0.9 \
  --confidence 0.7 \
  --eng-weeks 0.4 --design-weeks 0.2 --results-weeks 2.3 \
  --label "ios loader"
```

**Mode B (legacy — relative pct + value pre-computed):**
```bash
python /Users/macbook/.claude/skills/hyp-evaluation/scripts/compute_roti.py \
  --impact-pct 0.05 --value-usd 2628000 \
  --discount 0.9 --confidence 0.7 \
  --eng-weeks 0.4 --design-weeks 0.2 --results-weeks 2.3
```

Add `--json` for structured output (useful in batch). The script will warn if the inputs look mismatched (e.g. a pp delta plugged into `--impact-pct`, which is the bug pattern from earlier iterations).

### 6. Write the report

Use the output template in the next section.

## Output template

````markdown
# ROTI: <hypothesis title>

**Score: $<X> / week of time invested** · confidence: <low/medium/high> · effort: <N> weeks

## Impact chain
- Channel: <web | ios>
- Metric moved: `<canonical metric name>`
- Baseline: <e.g. 10% paywall→trial, 1.46M paywall views/yr>
- Estimated absolute lift: **+<X>pp** (= +<Y>% relative, e.g. 10% → 10.5%)
- pLTV @ 1-yr payback: $<X> (flagged prior unless measured)
- Chain math: <volume × delta_pp × downstream> = <extra_users/yr> × $<pLTV> = $<value/yr>
- Discount factor: <X> (reason: …)

## Confidence
- H/M/L: <…> → <30/50/70>%
- Reasoning: <one or two sentences on prior signal>

## Effort
- Engineering: <N> day(s) = <N> wks
- Design: <N> day(s) = <N> wks
- Time to results: <N> wks (sample size <S> for ±<X>pp MDE, net traffic <T>/wk)
- Total: <N> wks

## Calculation
```
ROTI = <delta_pp> × <volume> × <downstream> × $<pLTV> × <discount> × <conf>
       ─────────────────────────────────────────────────────────────────
                       <eng + design + results> wks
     = $<X> / wk
```

## pLTV sensitivity
- pLTV $30 → $<X>/wk · pLTV $60 (default) → $<X>/wk · pLTV $120 → $<X>/wk

## Recommendation
<Priority bucket: ship next / ship soon / deprioritise. If comparing against other hypotheses, say which it beats and which it loses to.>

## Notes / open questions
<Anything you had to assume; what the user could clarify to tighten the estimate.>
````

The user should be able to read the calculation line left-to-right with real numbers and immediately see where each component came from. That's the difference between a number they trust and a number they ignore.

## Writing to Supabase (modes 2 and 3)

The target table `public.hypotheses` (Supabase project `qqhxlxnqwrtetjljamsx`) has **two** ROTI columns:

- **`roti_report`** — text. Receives the full markdown report (the entire output template above).
- **`roti_score`** — integer. Receives the ROTI value in $/week (e.g. `17843`). Sort by this column to rank the backlog.

Workflow:

1. Read the row first to confirm it exists and to capture current values:
   ```sql
   select id, product, title, status, funnel, surface, main_metric, roti_score
   from public.hypotheses where id = '<uuid>';
   ```
   Use Supabase MCP `execute_sql`. If no row comes back, stop and ask the user.
2. Write **both** ROTI columns in one statement:
   ```sql
   update public.hypotheses
   set roti_report = $$<full markdown report>$$,
       roti_score  = <integer dollars/wk>
   where id = '<uuid>';
   ```
   Use `$$...$$` dollar-quoting so the markdown body can contain quotes and backticks without escaping. Round `roti_score` to nearest dollar — it's an integer column, no `$`/comma formatting.
3. Don't invent extra columns (`roti_confidence`, `payback_weeks`, etc.) — only `roti_report` and `roti_score` are wired up. Confidence and payback live inside the markdown.

For batch (mode 3): one `UPDATE` per row (Supabase MCP doesn't batch arbitrary updates), then return a sorted markdown table to chat (highest ROTI first) so the user can scan the queue quickly.

If the row is unknown until you've scored it (very rare — usually applies only to inline hypotheses turned into rows mid-conversation), use `INSERT INTO public.hypotheses (product, title, description, status, funnel, surface, main_metric, roti_report, roti_score) VALUES (...)` with `status='draft'`. The `id` and `created_at` will be filled by defaults.

## A worked example

Malwarebytes "simplify pricing page" — the canonical example from the ROTI source:

```
ROTI = 5% × $1.14M × 90% × 80%  /  (1 eng + 1 design + 3 results wks)
     = $410,400 × 0.8 / 5
     = $65,664 / 5
     ≈ $13,133 / wk
```

(The original deck rounds aggressively to "$8K/wk" — your computed number may differ by rounding, that's fine.) Compared to two alternative tests at $4K/wk and $6K/wk → simplify-pricing-page wins, runs first.

## When to ask, when to estimate

Default to estimating with priors — the user came here for a score, not a questionnaire. Ask exactly one clarifying question only if any of these are missing and would change the answer materially:

- The hypothesis doesn't pin to a single metric.
- Channel (web vs iOS) is genuinely ambiguous.
- Effort uncertainty spans an order of magnitude (e.g. 1 week vs 8 weeks).

Don't ask about discount factors or confidence buckets — pick a defensible value, name it in the output, and let the user push back.

## When ROTI breaks down

ROTI is a heuristic for prioritising **A/B-testable** hypotheses. It's the wrong tool for:

- Qualitative-only tests (usability, copy preference) — no $ outcome to denominate.
- Brand / positioning bets — value horizon longer than the framework assumes.
- Compliance / legal / accessibility work — non-negotiable, doesn't compete on ROTI.
- Tests where the meaningful outcome is learning, not lift.

If the hypothesis is one of these, say so in the output and skip the score.

## References (load only when needed)

- `references/roti-formula.md` — full formula, component definitions, common pitfalls.
- `references/impact-chain.md` — subscription value chain, per-metric $ value lookup, chain math examples.
- `references/effort-priors.md` — typical effort ranges for web vs iOS, sample-size pointers.
- `references/confidence-rubric.md` — anchors and examples for H/M/L confidence.
- `scripts/compute_roti.py` — deterministic ROTI calculator.
