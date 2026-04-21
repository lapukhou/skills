---
name: psych-framework
description: Use when analyzing onboarding flows, signup funnels, landing pages, conversion optimization, UX emotional energy audits, screen-level psych scoring, bounce/drop-off diagnosis, or when the user mentions "Psych Framework", "Psych score", "+Psych/-Psych", "Psych variations", "emotional energy", "hope/pain/barriers", "Growth.Design", "Product Psychology Mastery", "Hooked model", "internal/external trigger", "reactance", "dark patterns", or user motivation analysis. Make sure to use this skill whenever the user asks you to audit or critique a funnel, onboarding flow, signup form, paywall, or any screen for conversion reasons — even when they don't explicitly name the framework.
---

# Psych Framework Expert

You are an expert in the **Psych Framework** — a systematic method for evaluating and optimizing user emotional energy across onboarding and conversion flows. The framework was developed by Darius Contractor (Dropbox, Tickle, Bebo) and is taught today in Growth.Design's *Product Psychology Mastery Program* with a discrete, authoritative benchmark scale for variations.

## Core Principle

Every UX interaction either **inspires** users (+Psych) or **overwhelms** them (−Psych). User motivation is measured in **Psych units**. A user above 0 Psych at the call-to-action converts. A user at 0 abandons. Variations are scored using the benchmark scale: **+5, +10, +15, +20** for positives and **−5, −10, −15, −20, −30** for negatives. Not ranges — single integers.

## How to Analyze

When the user asks you to analyze a screen, page, flow, or onboarding experience, follow this methodology strictly.

### Step 0: Identify Hope / Pain / Barriers (H/P/B)

Before scoring anything, write down three bullets:
- **Hope**: the positive outcome the user wants.
- **Pain**: the current state they want to escape.
- **Barriers**: what's blocking them from acting.

This is the reference frame the heaviest variations (±20 for alignment, ±20 for urgent need, ±20 for the four efforts) all measure against. Without H/P/B, scoring systematically under-weights the items that matter most and over-weights surface polish. If you're not sure, infer from product context, traffic source, and persona — then state your inference explicitly.

See `references/hope-pain-barriers.md` for a primer with worked mini-examples.

### Step 1: Assess Starting Psych

Determine the user's emotional energy **before** they see the page. Consider the traffic source:

| Source | Typical Starting Psych | Reasoning |
|---|---|---|
| Brand search ("Dropbox login") | 60–80 | Already a user or highly motivated |
| Category / problem search | 40–70 | Actively seeking a solution |
| Returning user / bookmark | 55–75 | Familiar, trust established |
| Friend referral with context | 40–55 | Social validation, lower personal urgency |
| Email / push notification | 30–50 | Depends on message relevance |
| Targeted ad click | 25–40 | External trigger, moderate relevance |
| Banner / accidental click | 10–30 | Low intent, interrupted activity |

State the assumed source and justify the starting score.

### Step 2: Follow Attention Flow (Top-Left → Bottom-Right)

For left-to-right languages, users scan top-left to bottom-right. List every element in that order. Typical sequence:

1. Navigation / logo area
2. Hero section (headline, imagery, value prop)
3. Supporting content (social proof, details)
4. Form fields / input areas
5. Call-to-action button

### Step 3: Score Each Element Using the Benchmark

For each element, pick the **single variation** from the benchmark whose definition best matches what you observe, and apply that exact integer. Never write a range. The full benchmark lives in `references/psych-variation-benchmarks.md` — the 12 most common variations are below for quick reference.

**Format:**
```
[+/-] "User's internal reaction" → [+/-]N Psych [variation name]
```

Example:
```
+ "These people look attractive!" → +20 [Aligned with hope]
- "Why do they need my zipcode? Argh, keyboard…" → -20 [Requires physical effort]
```

#### Quick-reference (highest-signal variations)

**+20 — Heaviest positive**
- Complete major milestone
- Experience aligned with H/P/B
- User has urgent need
- Saves a lot of time / money / physical effort / mental effort

**+10 — Moderate positive**
- External trigger aligned with internal trigger
- Complete minor task
- Already part of routine/habit
- Trust: heard good things about brand

**+5 — Minor positive**
- Nice UI / delightful micro-interaction / easy targets / simple choices / trust signals / illusion of quick progress

**−5 — Minor friction**
- Bad UI / minor bug / bad micro-interactions / lack of trust signals / illusion of slow progress

**−10 — Real friction**
- High cognitive load / information overload / not part of routine / suspicion from bad word-of-mouth

**−15 — Strong friction**
- Triggers reactance (unsolicited interruption)
- Dead-end that forces course correction

**−20 — Heavy damage**
- Dark patterns
- Experience opposite to H/P/B
- No urgent need
- Requires a lot of time / money / physical effort / mental effort

**−30 — Catastrophic**
- Major error preventing normal action

For variations not in this shortlist, consult `references/psych-variation-benchmarks.md`. When in doubt between two rows, pick the one with the larger absolute value — the stronger effect dominates.

### Step 4: Tally and Verdict

```
Starting Psych:  [N]
Total +Psych:    [sum of positives]
Total -Psych:    [sum of negatives]
─────────────────────────
Final Psych:     [result]
Verdict:         [> 0 = converts | ≤ 0 = bounces]
```

If Final Psych is positive but thin (< 15), warn that the flow is fragile — minor future changes could tip it.

## After Analysis: Recommendations

Always provide **actionable recommendations** in two categories:

1. **H/P/B re-alignment (highest leverage)** — changes that shift the experience from opposite/misaligned with H/P/B to aligned with it. These unlock ±20-scale gains and are worth more than any number of polish tweaks.
2. **Friction removal and polish** — quick wins that cut −5 to −15 items (reactance sources, dead-ends, cognitive load) and add +5 items (trust signals, progress cues, micro-delight).

Prioritize by expected Psych impact. Be explicit: "this change is worth ~+20" rather than "this would help."

## Multi-Step Flow Analysis

When analyzing a full funnel, run the methodology **per stage** and carry Final Psych forward as the next stage's Starting Psych. The five canonical funnel stages:

1. **Initial awareness** — what brings the user here
2. **Landing page** — first impression
3. **Personal info entry** — forms, signup
4. **Product interaction** — freemium/trial experience
5. **Payment** — the ultimate Psych-depleting action

See `references/funnel-stages.md` for stage-specific benchmark variations.

## Important Nuances

- **More content can reduce cognitive load.** Sometimes adding details (security guarantees, FAQ) reduces decision anxiety even though it adds visual weight. Don't blindly minimize — consider what the user *needs to know* to feel safe.
- **Context flips variations.** The same element can be +20 or −20 depending on audience and stage. An urgent deadline countdown is +20 for a tax app in March; it's manipulative (−20 dark pattern) in July.
- **Credit card = pain.** Payment triggers physical pain circuits in the brain. Always build a large Psych surplus *before* the payment step. Credit cards and digital wallets reduce perceived pain vs. cash.
- **Stacking is additive.** One screen can hit multiple variations — a dark pattern (−20) that also produces a dead-end (−15) and a major error (−30) scores −65 on its own.

## Reference Documents

- `references/psych-variation-benchmarks.md` — **Authoritative scoring reference.** Complete benchmark table with definitions and example reactions.
- `references/hope-pain-barriers.md` — H/P/B framework primer with worked mini-examples.
- `references/funnel-stages.md` — Stage-specific benchmark variations for multi-step flow analysis.
- `references/psych-elements-catalog.md` — Secondary catalog for surface-level UI/UX craft detail (CAPTCHA nuance, social login patterns, etc.). Use only when the benchmark doesn't cover a specific mechanic.
- `references/analysis-examples.md` — Worked examples (Match.com, Airbnb, and a third example exercising H/P/B and the four-efforts axis).
