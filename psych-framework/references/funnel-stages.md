# Funnel Stage Analysis Guide

Benchmark-aligned variations to check at each canonical stage of a conversion funnel. When analyzing a multi-step flow, run the full 4-step methodology per stage and carry Final Psych forward as the next stage's Starting Psych.

All values in this guide use the discrete benchmark scale (±5, ±10, ±15, ±20, −30). Bracket-tagged variations trace back to `psych-variation-benchmarks.md`.

## Stage 1: Initial Awareness (Pre-Visit)

The user's emotional state **before** they see any page. This determines Starting Psych.

### +Psych factors (build Starting Psych)
- **Urgent or acute pain point** → **+20** [Urgent need to use the product]
- **Heard good things** about the brand → **+10** [Trust from good word-of-mouth]
- **Friend invite / personalized recommendation** → **+10** [External trigger aligned with internal trigger]
- **Seasonal or contextual relevance** (tax software in March) → **+20** [Urgent need]
- **Already a habitual user** → **+10** [Part of routine/habit]

### −Psych factors (drag Starting Psych)
- **Pain point isn't urgent right now** → **−20** [Doesn't have urgent need]
- **Heard bad things** about the brand → **−10** [Suspicion]
- **Accidental / forced visit** (misclick, redirect) → **−15** [Reactance] if interrupt-style
- **Unclear** how the product addresses their needs → **−5** [Small misalignment]

### Starting Psych estimation guide

| Traffic Source | Intent | Typical Range | Notes |
|---|---|---|---|
| Brand search ("Dropbox login") | Very high | 60–80 | Already a user or highly motivated |
| Category search ("best PM tool") | High | 50–70 | Actively shopping |
| Problem search ("how to share large files") | Medium-high | 40–60 | Has pain, hasn't picked solution |
| Friend referral with context | Medium | 40–55 | Social validation, low personal urgency |
| Friend referral without context | Low-medium | 30–45 | Trust in friend, unclear value |
| Targeted social media ad | Low-medium | 25–40 | External trigger, relevance helps |
| Display / banner ad | Low | 15–30 | Interrupted from other activity |
| Accidental click / redirect | Very low | 5–20 | Annoyed, looking for exit |

## Stage 2: Landing Page

First impression. Goal: build enough Psych to carry the user through later friction.

### +Psych variations to look for
- **Headline names the user's hope** → **+20** [Aligned with H/P/B]
- **Aspirational imagery** showing desired outcome → **+20** [Aligned with H/P/B]
- **Interactive value preview** (calculator, demo, sample output) → **+20** [Aligned with H/P/B — delivers hope before asking]
- **Specific numbers** ("$741/week avg", "4.8 stars") → **+20** [Aligned with hope — makes it tangible]
- **Trust signals** (logos, testimonials, press) → **+5** [Trust signals]
- **Clear visual hierarchy** → **+5** [Nice UI]

### −Psych variations to look for
- **Hero copy misses the user's actual hope** → **−20** [Opposite of H/P/B]
- **Fake-looking testimonials** → **−20** [Dark patterns]
- **Aggressive popup / modal on first visit** → **−15** [Reactance]
- **Crowded layout / too much text** → **−10** [Information overload]
- **Poor visual design / stock-looking images** → **−5** [Bad UI]
- **Slow page load** → **−10** [High cognitive load — user loses context]

### Key principle
Front-load +Psych. The landing page must build a Psych reserve large enough to absorb later friction. If this stage ends below +70, the funnel is already in trouble.

## Stage 3: Personal Information Entry

Almost always a net −Psych moment. Goal: minimize the damage.

### +Psych variations to look for
- **Social login / SSO** ("Continue with Google/Apple") → **+20** [Saves mental + physical effort]
- **Smart defaults / pre-filled values** → **+20** [Saves mental effort]
- **Only minimal fields required** → **+5** [Simple choices]
- **Context for why info is needed** → **+5** [Positive psychological insight]
- **Progress indicator** ("Step 1 of 3") → **+5** [Illusion of quick progress]
- **Value reminder near the form** → **+20** [Reinforces H/P/B alignment]

### −Psych variations to look for
- **Long form** (many fields) → **−20** [Requires mental + physical effort]
- **Premature data requests** (phone, address before proving value) → **−20** [Opposite of H/P/B — barrier elevated above hope]
- **Ambiguous fields** requiring thought → **−10** [High cognitive load]
- **Keyboard switching** on mobile (zipcode, phone) → **−20** [Requires physical effort]
- **Email verification gate** ("Check your inbox to continue") → **−15** [Dead-end forcing course correction]
- **CAPTCHA** → **−15** [Dead-end] or **−20** [Requires mental effort] if hard
- **No clear reason** for needing info → **−10** [Suspicion]

### Key principle
Every form field is a micro-negotiation. The user trades effort for perceived future value. Make the trade obvious and keep the effort side light.

## Stage 4: Product Interaction (Freemium / Trial)

Where users experience the product. Best opportunity to build massive Psych reserves.

### +Psych variations to look for
- **Quick time-to-value** (core benefit within minutes) → **+20** [Saves time + aligned with hope]
- **"Aha moment"** (value becomes visceral) → **+20** [Aligned with H/P/B] + **+15** [Major delight]
- **Completed core task** → **+10** [Complete minor task] or **+20** [Complete major milestone]
- **Repeat value** (use case recurs often) → **+10** [Becomes part of routine/habit]
- **Personalized experience** → **+20** [Aligned with H/P/B]
- **Social validation in-product** (other users, activity) → **+5** [Trust signals]

### −Psych variations to look for
- **Lengthy time-to-value** → **−20** [Requires time]
- **Setup friction** (extensive config before anything works) → **−20** [Requires mental + physical effort]
- **Empty state** (no content, feels dead) → **−15** [Dead-end]
- **Feature overload** → **−10** [Information overload]
- **Poor performance / bugs** → **−5** [Minor bug] to **−30** [Major error] depending on severity
- **Aggressive upsell during trial** → **−15** [Reactance]
- **Artificial limitations** that frustrate more than entice → **−20** [Opposite of H/P/B]

### Key principle
Product interaction is where you **earn the right to ask for money**. If Psych isn't high after this stage, no payment-page optimization will save the funnel.

## Stage 5: Payment

The ultimate Psych-depleting action. Spending money activates physical pain circuits (MIT research).

### +Psych variations to look for
- **Money-back guarantee** ("30-day refund, no questions") → **+20** [Saves money — removes risk]
- **Annual plan with meaningful discount** → **+20** [Saves money]
- **Trust signals at checkout** (payment logos, security badges) → **+5** [Trust signals]
- **Clear, transparent payment terms** → **+5** [Trust signals]
- **Value summary** restating what user gets → **+20** [Reinforces H/P/B]
- **Social proof near payment** ("Join 50,000+ customers") → **+5** [Trust signals]
- **Wide payment options** (card, PayPal, wallets) → **+5** [Easy targets]

### −Psych variations to look for
- **Inherent pain of spending** → **−20** [Requires money] — this always fires at payment
- **Price shock** (higher than expected) → **−20** [Requires money]
- **Hidden fees** revealed at checkout → **−20** [Dark patterns] + **−20** [Requires money] = **−40** stacked
- **Opaque billing** (unclear recurrence, hidden auto-renewal) → **−20** [Dark patterns]
- **No cancellation clarity** → **−10** [Suspicion]
- **Long payment form** → **−20** [Requires physical effort]
- **No SSL / unfamiliar processor** → **−10** [Suspicion] or **−20** [Dark pattern] if actively hiding

### Key principle
By payment, users need substantial Psych reserves. The payment step is always net-negative — the goal is ensuring the user arrives with enough Psych to survive the hit.

## Cross-Stage Analysis: The Psych Waterfall

When analyzing a full funnel, create a waterfall showing how Psych evolves across stages:

```
Stage 1 (Awareness):     Start 0   → End 55   (Starting Psych = 55)
Stage 2 (Landing):       Start 55  → End 72   (+17 net)
Stage 3 (Form):          Start 72  → End 52   (−20 net — social login saved it)
Stage 4 (Product):       Start 52  → End 87   (+35 net — aha moment hit hard)
Stage 5 (Payment):       Start 87  → End 52   (−35 net — price shock + form)
──────────────────────────────────────────────────────
Final: 52 Psych → CONVERTS (thin margin at payment)
```

Identify the **weakest transitions** (largest drops) and prioritize those for optimization. The stage with the biggest drop is where the funnel is bleeding out.
