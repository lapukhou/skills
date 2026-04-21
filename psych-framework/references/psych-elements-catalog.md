# Psych Elements Catalog (Secondary Reference)

> **This is a secondary reference for UI/UX craft detail.** The authoritative scoring scale lives in `psych-variation-benchmarks.md`. Use this catalog only when you need mechanic-level nuance (CAPTCHA specifics, social login patterns, payment form structure) that the benchmark table doesn't explicitly cover. When a catalog entry overlaps with a benchmark variation, the benchmark value wins.

Values in this catalog have been normalized to the benchmark scale (+5, +10, +15, +20 / −5, −10, −15, −20, −30). Each entry names the underlying benchmark variation in brackets so you can trace the scoring back.

## Visual Design

### +Psych
- **High-quality imagery** (real photos, not obvious stock) → **+5** [Nice UI] — upgrade to **+20** [Aligned with H/P/B] if the image directly shows the user's hoped-for outcome
- **Attractive visual design**: clean layout, good typography, professional feel → **+5** [Nice UI]
- **Whitespace and breathing room** → **+5** [Nice UI]

### −Psych
- **Low-quality or stock-looking images** → **−5** [Bad UI] or **−10** [Information overload] if cluttered
- **Poor visual design** (dated, amateurish) → **−5** [Bad UI]
- **Cluttered layout** → **−10** [Information overload]
- **Visual inconsistency** (mixed styles, broken alignment) → **−5** [Bad UI]

## Copy & Messaging

### +Psych
- **Clear value proposition** that names user's outcome → **+20** [Aligned with H/P/B]
- **Specific outcome language** ("Earn $741/week" beats "Earn extra money") → **+20** [Aligned with H/P/B — makes hope tangible]
- **Pain point acknowledgment** → **+5** to **+20** [Small alignment] or [Aligned with H/P/B] depending on depth
- **Action-oriented CTA text** ("View Photos", "Start Earning") → **+5** [Nice UI]; upgrade to **+20** if the CTA itself names the hope
- **Benefit-framed headlines** → **+5** [Positive psychological insight]

### −Psych
- **Vague or generic copy** ("Welcome to our platform") → **−5** [Small misalignment]
- **Wall-of-text** above the fold → **−10** [Information overload]
- **Jargon or technical language** the user doesn't understand → **−10** [High cognitive load]
- **Feature-focused instead of benefit-focused** → **−5** [Small misalignment]
- **Unclear next action** → **−15** [Dead-end forcing course correction]

## Trust & Credibility

### +Psych
- **Social proof** (customer count, testimonials, reviews) → **+5** [Trust signals]
- **Authority signals** ("#1 in category", press logos, awards) → **+5** [Trust signals]; upgrade to **+10** [Heard good things about brand] if the signal is a widely-recognized publication
- **Peer customer logos** (recognizable brands) → **+5** [Trust signals]
- **Authentic testimonials** (real names, photos, specific stories) → **+5** [Trust signals]
- **Security badges** (SSL, payment logos, compliance) → **+5** [Trust signals]
- **Money-back guarantee** → **+20** [Saves money — removes the "what if I hate it" cost risk]
- **Host/seller protection** (marketplace insurance) → **+20** [Barrier removal — aligned with H/P/B]

### −Psych
- **No trust signals** → **−5** [Lack of trust signals]
- **Fake-looking testimonials** → **−20** [Dark patterns]
- **No SSL / security indicators** → **−10** [Suspicion] or escalate to **−20** [Dark patterns] if actively hiding
- **Spam signals** (excessive claims, unrealistic promises) → **−10** [Suspicion]
- **No company identity** → **−5** [Lack of trust signals]

## Forms & Input

### +Psych
- **Smart defaults** (pre-selected options matching most users) → **+20** [Saves mental effort]
- **Progressive disclosure** (only essential fields first) → **+5** [Simple choices]
- **Inline validation** (real-time input feedback) → **+5** [Delightful micro-interaction]
- **Social login / SSO** ("Continue with Google") → **+20** [Saves mental + physical effort]
- **Context for why info is needed** ("We'll use this to personalize") → **+5** [Positive psychological insight]

### −Psych
- **Long forms** (many fields) → **−20** [Requires physical + mental effort] for genuinely long; **−10** [High cognitive load] for moderate
- **Unnecessary fields at current stage** (phone on first visit) → **−20** [Opposite of H/P/B — elevates barrier above hope]
- **Unclear field labels** → **−10** [High cognitive load]
- **Fields requiring research** ("What's your company size?") → **−20** [Requires mental effort]
- **Keyboard switching** (zipcode, phone on mobile) → **−20** [Requires physical effort]
- **No autofill support** → **−5** [Bad UI]
- **CAPTCHA** (especially hard-to-read) → **−15** [Dead-end friction] or **−20** [Requires mental effort]

## Interaction & Flow

### +Psych
- **Immediate value preview** (results before signup) → **+20** [Aligned with H/P/B — delivers on hope before asking]
- **Interactive elements** (calculators, configurators) → **+20** [Aligned with H/P/B] when they personalize; **+5** [Curious to try something] otherwise
- **Progress indicators** → **+5** [Illusion of quick progress]
- **Quick time-to-value** → **+20** [Saves time + aligned with hope]
- **Undo / reversibility signals** ("You can change this later") → **+20** [Removes barrier]

### −Psych
- **Gated content** (signup before any value) → **−20** [Barrier elevated above hope]
- **Unexpected steps** (flow longer than anticipated) → **−15** [Dead-end]
- **No progress indicator** → **−5** [Illusion of slow progress]
- **Slow loading** → **−10** [High cognitive load — user loses context] per several seconds
- **Forced choices** (decisions user isn't ready to make) → **−15** [Reactance]
- **Dead ends / errors with no recovery** → **−15** [Dead-end] or **−30** [Major error] if progress is blocked

## Pricing & Payment

### +Psych
- **Free trial / freemium** → **+20** [Saves money — removes payment barrier now]
- **Transparent pricing** (clear, no hidden fees) → **+5** [Trust signals]
- **Multiple payment options** (card, PayPal, Apple Pay) → **+5** [Easy targets]
- **Familiar payment UI** → **+5** [Trust signals]
- **Money-back guarantee** → **+20** [Removes money barrier]
- **Annual discount framing** ("Save 20% with annual") → **+20** [Saves money]

### −Psych
- **Price shock** (higher than expected) → **−20** [Requires a lot of money]
- **Hidden fees** at checkout → **−20** [Dark pattern] + **−20** [Requires money] = **−40** stacked
- **Limited payment options** → **−5** [Bad UI]
- **Unclear billing terms** ("When charged? How to cancel?") → **−10** [High cognitive load]
- **No refund policy** → **−10** [Suspicion]
- **Payment before value** → **−20** [Opposite of H/P/B]

## Emotional & Psychological Triggers

### +Psych
- **Aspirational imagery** (shows desired outcome) → **+20** [Aligned with hope]
- **Authentic scarcity / urgency** ("Only 3 left", deadlines) → **+20** [Urgent need]
- **Reciprocity** (give something free first) → **+20** [Overdelivers / aligned with H/P/B]
- **Personalization** (content tailored to user) → **+20** [Aligned with H/P/B]
- **Community belonging** ("Join 10,000+ members") → **+10** [Trust — good things about brand]
- **Loss aversion framing** ("Don't miss out") → **+5** [Positive psychological insight]

### −Psych
- **Fear / anxiety triggers** (scare tactics, aggressive countdowns) → **−20** [Dark patterns]
- **Manipulative urgency** (fake scarcity) → **−20** [Dark patterns]
- **Comparison overload** (paradox of choice) → **−10** [Information overload]
- **Negative framing** (focus on what user loses) → **−5** [Small misalignment]
- **Guilt-tripping opt-outs** ("No thanks, I don't want to save money") → **−20** [Dark patterns]
