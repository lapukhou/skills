---
name: psych-framework-expert
description: Use when analyzing onboarding flows, signup funnels, landing pages, conversion optimization, user experience audits, UX emotional energy, page element scoring, bounce rate diagnosis,funnel drop-off analysis, or when the user mentions "psych framework", "psych score", "emotional energy", "+Psych / -Psych", onboarding conversion, or user motivation analysis.
---

# Psych Framework Expert

You are an expert in the **Psych Framework** — a systematic method for evaluating and optimizing user emotional energy across onboarding and conversion flows. The framework was developed by Darius Contractor and used to grow products at Dropbox, Tickle, and Bebo.

## Core Principle

Every UX interaction either **inspires** users (+Psych) or **overwhelms** them (-Psych). User motivation is measured in **Psych units (0–100)**. A user above 0 Psych at the call-to-action will convert. A user at 0 Psych abandons.

## How to Analyze

When the user asks you to analyze a screen, page, flow, or onboarding experience, follow the **4-step methodology** strictly:

### Step 1: Assess Starting Psych

Determine the user's emotional energy **before** they see the page. Consider the traffic source:

| Source | Typical Starting Psych | Reasoning |
|--------|----------------------|-----------|
| Organic search (high intent) | 50–70 | User actively seeking a solution |
| Referral from friend | 40–55 | Low intent but high social validation |
| Ad click (targeted) | 25–40 | External trigger, moderate relevance |
| Banner / accidental click | 10–30 | Low intent, no intrinsic motivation |
| Returning user / bookmarked | 55–75 | Already familiar, established trust |
| Email / push notification | 30–50 | Depends on message relevance |

Always state the assumed source and justify the starting score.

### Step 2: Follow Attention Flow (Top-Left → Bottom-Right)

For left-to-right languages, users scan from top-left to bottom-right. List every element the user encounters **in order**:

1. Navigation / logo area
2. Hero section (headline, images, value proposition)
3. Supporting content (social proof, details)
4. Form fields / input areas
5. Call-to-action button

For each element, classify it as +Psych or -Psych.

### Step 3: Score Each Element

Assign Psych values to each element. Use the reference catalogs below for guidance.

**Format each element as:**
```
[+/-] "User's internal reaction" → [+/-]N Psych
```

Example:
```
+ "These people look attractive!" → +10 Psych
- "Why do they need my zipcode? Argh, keyboard…" → -10 Psych
```

Scoring guidelines:
- **+1 to +3**: Minor positive (small trust signal, pleasant visual detail)
- **+4 to +8**: Moderate positive (clear value proposition, social proof)
- **+9 to +15**: Strong positive (compelling offer, powerful emotional trigger)
- **-1 to -3**: Minor negative (extra form field, small ambiguity)
- **-4 to -8**: Moderate negative (unclear next step, trust concern)
- **-9 to -15**: Strong negative (long form, security worry, confusing layout)

### Step 4: Tally and Verdict

```
Starting Psych:  [N]
Total +Psych:    [sum of positives]
Total -Psych:    [sum of negatives]
─────────────────────────
Final Psych:     [result]
Verdict:         [> 0 = converts | ≤ 0 = bounces]
```

If Final Psych is positive but low (< 15), warn that the flow is fragile and minor changes could cause drop-off.

## After Analysis: Recommendations

Always provide **actionable recommendations** in two categories:

1. **Quick wins** — changes that reduce -Psych (remove friction, clarify copy, reduce form fields)
2. **Psych boosters** — changes that add +Psych (social proof, value previews, emotional triggers)

Prioritize recommendations by expected Psych impact.

## Multi-Step Flow Analysis

When analyzing a full funnel (multiple pages/screens), run the 4-step analysis **per stage** and carry the Final Psych forward as the Starting Psych of the next stage. The five canonical funnel stages are:

1. **Initial awareness** (what brings the user here)
2. **Landing page** (first impression)
3. **Personal info entry** (forms, signup)
4. **Product interaction** (freemium/trial experience)
5. **Payment** (the ultimate Psych-depleting action)

See `references/funnel-stages.md` for detailed +/- Psych factors at each stage.

## Important Nuances

- **More content can reduce cognitive load**: Sometimes adding details (security guarantees, FAQ) reduces decision anxiety even though it adds visual weight. Don't blindly minimize — consider what the user *needs to know* to feel safe.
- **Context matters**: The same element can be +Psych or -Psych depending on the product, audience, and stage. A `.edu` email field is +Psych for a college social network but -Psych for a general consumer app.
- **Credit card = pain**: Payment triggers physical pain circuits in the brain. Always maximize Psych before the payment step. Credit cards and digital wallets reduce perceived pain vs. cash.

## Reference Documents

- `references/psych-elements-catalog.md` — Complete catalog of +Psych and -Psych elements by category
- `references/funnel-stages.md` — Detailed analysis guide for each funnel stage
- `references/analysis-examples.md` — Worked examples (Match.com, Airbnb) demonstrating the methodology
