# Hope, Pain, Barriers (H/P/B)

The reference frame for every Psych analysis. The heaviest-weighted variations in the benchmark (±20 for alignment, ±20 for urgent need, ±20 for the four efforts) all depend on knowing what the user actually hopes for, what they're in pain about, and what's blocking them. Without a clear H/P/B read, Claude will systematically under-score the big items and over-weight surface polish.

## The Three Dimensions

**Hope** — The *positive* outcome the user is reaching for. The dream state, the version of themselves or their situation that the product promises. Answer: "If this works, what changes?"

**Pain** — The *current* state that pushes the user toward action. What hurts, what's frustrating, what's wasting their time or money right now. Answer: "What's the thing they want to stop?"

**Barriers** — The *obstacles* between the user and their hope. Fears, costs, skill gaps, trust issues, past bad experiences, inertia. Answer: "What's keeping them from just doing it?"

Hope pulls. Pain pushes. Barriers block. All three must be named to score a flow accurately.

## How to Infer H/P/B

### Signal 1 — Product context

Read the landing page copy, app name, and value proposition. The marketing often names hope directly ("Never lose a file again", "Meet your match"). Pain is sometimes implied by what the hope replaces.

### Signal 2 — Traffic source

- **Problem search** ("how to share large files"): the pain is explicit in the query; hope is the inverse.
- **Brand search** ("Dropbox login"): hope is already validated; barriers are low; pain is routine access.
- **Ad click** with specific targeting: hope comes from the ad's promise, pain from the targeting persona, barriers from skepticism about a stranger's offer.
- **Referral from friend**: barriers around trust are lower; hope is whatever the referrer promised.

### Signal 3 — Persona / user type

If the user is named in the prompt (e.g., "a freelance designer evaluating invoicing tools"), derive H/P/B from the role:
- *Hope*: the professional outcome they'd brag about.
- *Pain*: the daily friction of their workflow.
- *Barriers*: switching cost, tool lock-in, learning curve.

### Signal 4 — Stage of journey

A first-time visitor's H/P/B is mostly about evaluating whether the product is worth their time. A returning user's H/P/B is about actually completing the job. Don't confuse the two — a landing page optimized for "is this legit" (first-visit) will feel like pointless friction to someone just trying to log back in.

## Worked Mini-Examples

**Dating app (first-time visitor)**
- *Hope*: meet someone compatible, not be lonely, feel desired.
- *Pain*: loneliness, awkward singles scene, wasted time on bad dates, fear of missing out.
- *Barriers*: vulnerability, profile embarrassment, privacy concern, past bad online-dating experience.
- *Implication for scoring*: Attractive, real-looking photos → **+20** (aligned with hope). Asking for zipcode on the first screen → **−20** (privacy barrier).

**B2B SaaS invoicing tool (freelancer evaluating)**
- *Hope*: look professional, get paid faster, stop doing math.
- *Pain*: late payments, manual spreadsheets, tax-time panic, client chase emails.
- *Barriers*: cost vs. current free setup, migration effort, fear of the tool being too complex.
- *Implication for scoring*: A 30-second invoice preview demo → **+20** (saves mental effort). A "book a demo" gate before showing anything → **−20** (misaligned — freelancer wants to self-serve).

**Tax software in March (individual filer)**
- *Hope*: get the refund, be done, not get audited.
- *Pain*: deadline stress, confusing forms, fear of mistakes.
- *Barriers*: cost, fear of missing deductions, previous year's trauma.
- *Implication for scoring*: Prominent deadline countdown → **+20** (urgent need). Same product in July → the urgent-need variation flips to **−20**.

**Healthcare appointment booking (patient with symptoms)**
- *Hope*: see a doctor soon, get reassurance, feel better.
- *Pain*: symptom anxiety, long waits, insurance confusion.
- *Barriers*: finding an in-network doctor, navigating the portal, phone-tree hell.
- *Implication for scoring*: "First available in 2 days" shown immediately → **+20** (saves time + aligned with hope). Requiring insurance ID number before showing any doctor → **−20** (barrier elevated above hope).

## Applying H/P/B in the Analysis

When running the 4-step methodology:

1. **Write H/P/B explicitly at the top** of the analysis (Step 0). Three bullets, one sentence each. This becomes the lens for every element score that follows.
2. **Check every element against H/P/B**. For each UI element, ask: does this hit one of the user's hopes, pains, or barriers? If yes → score a ±20 variation. If no → score a surface variation (+5 / −5 to −15).
3. **Name the H/P/B dimension in the reaction line**. Instead of just "+20 aligned with H/P/B", write "+20 — directly addresses **pain** (late payments)". The dimension-tagging helps the user see *why* the element scored heavy.
4. **The strongest recommendation is always H/P/B-rooted**. Quick-win suggestions that reduce friction are useful, but the biggest wins come from re-aligning an element with H/P/B (or removing one that's opposed to it).

## The H/P/B Leverage Principle

Surface variations max out at ±5 per element. H/P/B variations are ±20. **One well-aligned H/P/B hit is worth four nice UIs.** Conversely, one H/P/B misalignment can't be rescued by any amount of polish. When auditing a product, hunt for H/P/B wins first — they're the difference between "clean landing page" and "landing page that converts."
