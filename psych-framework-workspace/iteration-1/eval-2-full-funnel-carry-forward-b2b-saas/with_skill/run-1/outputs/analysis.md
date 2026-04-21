# Taskline Signup Funnel — Full Psych Waterfall Audit

## Step 0 — Hope / Pain / Barriers (the lens)

Persona: **engineering manager at a 50-person startup, evaluating 3 tools in an afternoon, no fire.**

- **Hope**: Find a Jira alternative that's lighter, faster, and doesn't require a Jira admin. Look good in front of the team by picking a tool engineers will actually use. Get the evaluation off the plate today.
- **Pain**: Jira (or whatever they're on) is heavy, slow, and hated by the team. Three tabs open, afternoon burning, decision fatigue setting in. Evaluating is itself the annoying chore.
- **Barriers**: No acute deadline — can always punt the decision. Switching cost (migration, team retraining). Skepticism that the 4th "Jira alternative" they've seen this year is any different. Unwilling to book sales calls or give phone numbers this early. Budget approval later.

Key implication: this user has **no urgent need** (a structural −20 drag on the funnel), is **evaluating in parallel** (every friction step risks them tabbing to a competitor), and wants to **self-serve evaluate the product**, not be sold to. Every element gets scored against this.

---

## Stage 1 — Awareness

User is warm from a 1500-word positive review blog post calling Taskline "the best Jira alternative for small teams." They're in comparison-shopping mode, not buy-now mode.

| Element | Reaction | Score |
|---|---|---|
| Positive 1500-word review from a recognized blog | + "A real writer spent real time on this — probably not a paid placement." | **+10** [Trust: heard good things about brand] |
| Review explicitly frames it against Jira ("best Jira alternative for small teams") | + "That's exactly my situation — small team, sick of Jira." | **+20** [Aligned with H/P/B — matches hope] |
| No acute deadline, just evaluating | − "I could always do this next week." | **−20** [Doesn't have urgent need] |
| Category: PM tool (familiar territory, ~3rd eval today) | − "Here we go again, another PM tool demo." | **−10** [Not part of routine / decision fatigue] |

**Starting Psych: 40** (category-search-ish traffic, review-warmed referral, mid-range for the source type).

```
Starting Psych:   40
+Psych:          +30
−Psych:          −30
─────────────────────
Stage 1 Final:    40
```

Interpretation: the review earned trust and H/P/B-alignment, but the lack of urgent need cancels it. The user arrives interested, not committed.

---

## Stage 2 — Landing Page

Starting Psych: **40**

| Element (top-left → bottom-right) | Reaction | Score |
|---|---|---|
| Headline: *"Modern task tracking for engineers"* | − "Generic. 'Modern' means nothing. Doesn't say how it's different from Jira or anything else." | **−20** [Opposite of H/P/B — the hope was "lighter than Jira," this says nothing about that] |
| Hero screenshot: clean Kanban board | + "Okay, visually uncluttered — that is different from Jira." | **+20** [Aligned with H/P/B — shows the "lighter" hope visually] |
| Logos of 6 recognizable mid-size startups | + "If those teams trust it, it's probably real." | **+10** [Trust: heard good things about brand — peer validation] |
| 3 testimonials, all clearly stock-photo | − "Are these real people? This looks like a template." | **−20** [Dark patterns — fake-looking testimonials read as deceptive] |
| "Start free trial" CTA (clear, simple) | + "Fine, I can try it without talking to anyone." | **+5** [Easy targets / simple choices] |
| Page load ~4 seconds | − "Come on… for a tool that's supposed to be fast?" | **−10** [High cognitive load — user loses context; also undermines the "modern/fast" promise] |

```
Starting Psych:   40
+Psych:          +35
−Psych:          −50
─────────────────────
Stage 2 Final:    25
```

Interpretation: the landing page is **net −15**, which is disastrous at the stage where you're supposed to be *building* a Psych reserve. The Kanban screenshot and logos do real work, but the generic headline and fake testimonials each eat a −20 bite. A 4-second load for a tool marketed as "modern" is also self-contradictory — the medium undermines the message.

**This is the first major bleed.** The page should be leaving the user at ~70 Psych, not 25.

---

## Stage 3 — Signup Form

Starting Psych: **25**

6 fields: work email, company name, team size (dropdown), role (dropdown), phone number (required), password with complex requirements. No SSO.

| Element | Reaction | Score |
|---|---|---|
| Work email field | − "Fine, standard." | **−5** [Baseline minor friction — expected but still effort] |
| Company name field | − "Why? Just let me in." | **−5** [Small portion misaligned — unclear why needed] |
| Team size dropdown | − "You're segmenting me for sales. I'm just evaluating." | **−10** [Suspicion — smells like sales qualification] |
| Role dropdown | − "Same thing. You're going to route me to a rep." | **−10** [Suspicion, stacking with team-size] |
| **Phone number required** | − "Absolutely not. A PM tool does not need my phone. This is a sales trap." | **−20** [Opposite of H/P/B — privacy barrier elevated above hope; also dark-pattern-adjacent when info isn't needed for the product] |
| Complex password requirements, no password manager hint | − "Symbol, number, uppercase… let me open 1Password." | **−10** [High cognitive load + physical effort in the middle of evaluation] |
| **No SSO** (no "Continue with Google / Microsoft / Okta") | − "Every other B2B tool has Google SSO. Why am I typing?" | **−20** [Missing the biggest Psych saver at this stage — saves mental + physical effort when present; its absence is a heavy drag for a dev-tool audience] |
| No value reminder near form | − "Wait, why am I filling this out again?" | **−5** [Lack of reinforcement at the micro-negotiation moment] |

```
Starting Psych:   25
+Psych:           +0
−Psych:          −85
─────────────────────
Stage 3 Final:   −60
```

Interpretation: **the form is where the funnel dies.** The user entered at 25 (already fragile) and gets hit with −85 Psych. Final of −60 means most users **bounce here** — probably at the phone field specifically, which is the single most offensive field on the page for this persona.

A 50-person-startup EM does not give out their personal phone to trial a PM tool. They close the tab and open the next competitor's page.

**This is the single biggest bleed in the entire funnel.**

---

## Stage 4 — Product Onboarding Wizard

Starting Psych: **−60** (user would realistically have bounced; we'll continue the analysis hypothetically for the survivors who powered through).

7-step wizard, ~12 minutes, no skip: create project → invite teammates → configure statuses → set up integrations → pick template → notification prefs → tour.

| Element | Reaction | Score |
|---|---|---|
| Forced 7-step wizard before touching the product | − "I can't even LOOK at the app until I do all this?" | **−20** [Requires a lot of time + mental effort — lengthy time-to-value] |
| No "Skip for now" | − "I don't want to commit to a template or invite people yet — I'm evaluating." | **−15** [Dead-end forcing course correction — no escape hatch] |
| Forced to invite teammates on Step 2 | − "I'm not dragging my team into a tool I haven't even tried." | **−20** [Opposite of H/P/B — barrier (social/political cost of inviting) elevated above hope] |
| Forced to configure statuses, integrations | − "This is exactly the Jira-admin overhead I'm trying to escape." | **−20** [Opposite of H/P/B — the hope was "lighter than Jira"; this screen IS Jira] |
| Take a tour (step 7) after 11 minutes of setup | − "A tour AFTER the setup? I already figured it out." | **−10** [Information overload / badly timed] |
| Completing the wizard (milestone) | + "Alright, it's set up." | **+10** [Complete minor task — you'd want +20 for a major milestone, but the user didn't get real product value, just completed chores] |
| Time-to-value ~12 minutes before seeing actual workflow | − "I've burned 12 minutes. Competitor #3 is still open." | **−20** [Requires a lot of time / lengthy time-to-value] |

```
Starting Psych:  −60
+Psych:          +10
−Psych:         −105
─────────────────────
Stage 4 Final:  −155
```

Interpretation: the onboarding is **not product interaction — it's product administration**. Stage 4 is supposed to be where the user hits an "aha moment" and Psych rockets up to ~+80. Instead, the wizard recreates exactly the Jira-heavy experience the user came here to escape. This is a tonal contradiction with the marketing, which is the most expensive kind of mistake — you paid to attract the user on a promise, then broke the promise in the first 12 minutes.

**This is the second biggest bleed.** Even users who survive the form die here.

---

## Stage 5 — Paywall (Day 14)

Starting Psych: **−155** (nobody is arriving here in a positive state, but let's score the surface)

Hard modal: "Your trial ended. Pick a plan to continue." $15 / $29 / $49 per user/month. No annual discount. Credit card required. 14-day money-back guarantee.

| Element | Reaction | Score |
|---|---|---|
| Hard modal blocking app access on day 14 | − "I can't even export my data? I'm locked out?" | **−15** [Reactance — unsolicited, forced interruption blocking work] |
| "Pick a plan to continue" with no value recap | − "Pay for what, exactly? Remind me why." | **−5** [Missed opportunity to reinforce H/P/B] |
| Three plans, no feature differentiation shown | − "What's the difference between Pro and Enterprise? I have to think." | **−10** [High cognitive load] |
| $29/user/mo Pro × 50 people = $1,450/mo ≈ $17,400/yr | − "That's a real number. I need procurement approval." | **−20** [Requires a lot of money] |
| **No annual discount shown** | − "Every B2B tool offers ~20% off annual. Where is it?" | **−20** [Opposite of H/P/B — and a missed +20; the *absence* of the annual save signals the pricing isn't optimized for the buyer] |
| Credit card required to continue (after trial, not up front) | − "Gate AFTER I've used it 14 days? Fine, but annoying." | **−20** [Requires money — classic payment pain circuit] |
| 14-day money-back guarantee | + "Okay, at least I'm not locked in." | **+20** [Saves money — removes risk, aligned with hope] |
| No payment-logo / security badge mention | − "Generic checkout. Who's processing this?" | **−5** [Lack of trust signals] |

```
Starting Psych:  −155
+Psych:           +20
−Psych:           −95
─────────────────────
Stage 5 Final:   −230
```

Interpretation: the paywall itself is mediocre but **not catastrophic in isolation** — a money-back guarantee, a card-required trial, and tiered pricing are all defensible. The catastrophe is the Psych debt the user is carrying in. At day 14, after the wizard pain and form pain, the paywall is the final straw, not the primary cause.

---

## The Psych Waterfall

```
Stage 1 (Awareness):     Start  +40  → End   +40   ( +0 net)
Stage 2 (Landing):       Start  +40  → End   +25   (−15 net)
Stage 3 (Signup form):   Start  +25  → End   −60   (−85 net)  ← BIGGEST BLEED
Stage 4 (Onboarding):    Start  −60  → End  −155   (−95 net)  ← SECOND BIGGEST BLEED
Stage 5 (Paywall):       Start −155  → End  −230   (−75 net)
──────────────────────────────────────────────────────────────
Final Psych: −230  →  BOUNCES catastrophically (realistically by Stage 3)
```

The funnel never builds a Psych reserve. Stage 2 should have ended near +70; it ended at +25. From there it's a straight drop.

---

## Where You're Bleeding — Ranked

### 1. Stage 3, the signup form — fix FIRST (biggest, cheapest fix)

The form alone costs **−85 Psych**. Three changes reclaim most of it:

- **Add Google / Microsoft / Okta SSO.** One click replaces 6 fields. This is a **+20** swing (saves mental + physical effort) and it removes the phone-field objection for the SSO path. For a B2B engineering audience, SSO is table stakes.
- **Remove the phone field, or make it optional.** On its own this is a **+20** swing (removes the opposite-of-H/P/B barrier). Phone numbers on a B2B trial form read as "a sales rep is going to call me in 3 hours," which is exactly what this persona is evaluating tools to avoid.
- **Drop team size + role, or move them to a post-signup welcome screen.** Another **+10–15** swing. You can sales-qualify *after* the user has seen value, not before.

Estimated impact: **+50 Psych swing on Stage 3 alone.** This single stage's fix probably doubles top-of-funnel conversion.

### 2. Stage 4, the onboarding wizard — fix SECOND (biggest H/P/B contradiction)

The wizard costs **−95 Psych** and, worse, it actively contradicts the marketing promise. Two changes:

- **Drop the user into a pre-populated sample project immediately.** Let them click around, drag a card, feel the speed — inside 30 seconds, not 12 minutes. This is a **+20** [aligned with H/P/B — delivers hope before asking] plus a **+20** [saves time] swing.
- **Make every setup step skippable, and defer team invites to after the "aha."** A "Skip for now" link converts the dead-end (−15) into optional polish. Team invites specifically should come after the user has found one thing they like — otherwise you're asking them to stake political capital on a tool they haven't evaluated.

Estimated impact: **+60 Psych swing on Stage 4** and, more importantly, the product finally matches the "lighter than Jira" promise.

### 3. Stage 2, the landing page — fix THIRD

Three specific items:

- **Rewrite the headline to name the hope.** "Modern task tracking for engineers" is generic. Something like "Task tracking that doesn't need a Jira admin" (or whatever aligns with your actual positioning) is a **+30 swing** — from −20 [opposite H/P/B] to +20 [aligned with H/P/B] — more leverage than any other single-line change in the funnel.
- **Replace stock testimonials with real quotes + real photos + real names + company.** Even two real ones beat three fake-looking ones. This is a **+25 swing** — from −20 [dark pattern] to +5 [trust signals].
- **Fix the 4-second page load.** Target <1.5s. **+10 swing** and, importantly, removes the self-contradiction where "modern/fast" software loads slowly.

Estimated impact: **+65 Psych swing on Stage 2.**

### 4. Stage 5, the paywall — fix FOURTH (won't matter until 1–3 are fixed)

- **Add an annual plan with a real discount** (e.g., 20% off, 2 months free). This is a **+20** swing from "no save" to "saves money," and gives procurement a reason to pick annual.
- **Replace the hard modal with a soft paywall** — let users keep reading existing projects, export data, and only gate creating new work. This converts reactance (−15) into a calmer upgrade moment.
- **Re-state value at the paywall**: "Your team created 47 tasks and closed 12 this trial. Continue the momentum." A value summary is **+20** [reinforces H/P/B] and turns payment from a tax into a continuation.

Estimated impact: **+45 Psych swing on Stage 5.**

---

## Projected Waterfall After Fixes 1 + 2 + 3

```
Stage 1 (Awareness):      Start  +40  → End   +40
Stage 2 (Landing, fixed): Start  +40  → End   +90    (+50 net from headline, real testimonials, load)
Stage 3 (SSO form):       Start  +90  → End   +80    (−10 net — one click instead of six fields)
Stage 4 (Sample project): Start  +80  → End  +130    (+50 net — aha moment in seconds)
Stage 5 (Soft paywall):   Start +130  → End   +55    (−75 net — payment always hurts)
──────────────────────────────────────────────────────────────
Final Psych: +55  →  CONVERTS (healthy margin)
```

---

## Tally & Verdict (current state)

```
Final Psych:  −230
Verdict:      Bounces — realistically at Stage 3 (the form), before users ever reach the product.
```

**Fix order: Form → Onboarding → Landing → Paywall.** The form is the cheapest, highest-leverage fix; the onboarding is the biggest brand-promise contradiction; the landing page sets the narrative; the paywall is a survivable tax once the upstream stages actually build Psych.
