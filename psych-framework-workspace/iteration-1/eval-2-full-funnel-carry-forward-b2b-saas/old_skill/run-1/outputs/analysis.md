# Psych Analysis: Taskline B2B Signup Funnel

## Context
- Product: Taskline — B2B task-tracking SaaS (Jira alternative)
- Persona: Engineering manager at a 50-person startup, evaluating 3 tools in an afternoon
- Traffic source: Referral from a positive 1500-word review blog ("best Jira alternative for small teams")
- Intent: Evaluative, not urgent. No fire. Comparative shopping mode.

---

## Stage 1: Awareness (Pre-Visit)

### Step 1: Starting Psych
The user arrives after reading a positive 1500-word third-party review calling Taskline "the best Jira alternative for small teams." That's a substantive, specific endorsement — higher social validation than a casual mention, and category-relevant. But they're evaluating 3 tools in one afternoon and have no acute pain. Comparative intent, not urgent.

This sits between a "category search" (50–70) and a "friend referral with context" (40–55). The endorsement is strong and specific, but the intent is shopping-mode, not "fix my problem today."

**Starting Psych: 0 baseline → pre-visit energy brings them to 50**

### Step 2: Attention Flow (pre-visit mental state)
1. Reads review headline: "best Jira alternative for small teams"
2. Reads review body — detailed, positive
3. Thinks "50-person team, we might outgrow our current tool — worth a look"
4. Clicks through to Taskline

### Step 3: Element Scoring

**+Psych:**
- "A whole blog wrote 1500 words calling this the best Jira alternative — that's a real endorsement" → +12
- "'For small teams' — that's literally us" (specificity of fit) → +6
- "Jira alternative — so I know the category, I don't have to learn a new paradigm" → +4

**-Psych:**
- "I still have to evaluate two other tools today, so I'm not committing to anything" → -4
- "No urgent pain — our current setup kinda works" → -6
- "Reviews can be sponsored, I'll believe it when I see it" → -2

### Step 4: Tally
```
Starting Psych:   0
Total +Psych:    +22
Total -Psych:    -12
──────────────────────
Stage 1 End:     50
```

Carry forward: **50 Psych** entering the landing page.

---

## Stage 2: Landing Page

### Step 1: Starting Psych
**50** (from Stage 1)

### Step 2: Attention Flow
1. Page starts loading (~4s wait)
2. Headline: "Modern task tracking for engineers"
3. Hero screenshot of a clean Kanban board
4. Logos of 6 recognizable mid-sized startups
5. Testimonials (three, all with stock-photo look)
6. "Start free trial" CTA

### Step 3: Element Scoring

**+Psych:**
- "Clean Kanban — looks like a real modern tool, not legacy Jira" (hero screenshot) → +7
- "I recognize those 6 startups — if they trust it, it's probably legit" (peer logos) → +6
- "'For engineers' — they're speaking to me, not to generic PMs" (copy specificity) → +4
- "'Start free trial' — I can try before I buy" → +5

**-Psych:**
- "Why is this taking so long to load? [~4s]" — roughly -2 to -3 per second of unexpected wait; at 4s this reads as sluggish but not catastrophic → -8
- "'Modern task tracking for engineers' — okay but what's actually different? Vague." (headline is a feature-noun, not a benefit or wedge) → -4
- "These three testimonials all look like the same stock photo shoot — are these even real customers?" (fake-looking testimonials actively destroy trust, worse than no testimonials) → -7
- "Slow loading on a tool that's supposed to be 'modern' — red flag for product quality" (compounds the load-time hit) → -3

### Step 4: Tally
```
Starting Psych:   50
Total +Psych:    +22
Total -Psych:    -22
──────────────────────
Stage 2 End:     50
```

**The landing page is a wash. It nets zero.** For an engineer evaluating three tools, "neutral" is effectively a loss — they'll remember the stock testimonials and the slow load, and those will bias the comparison later.

Carry forward: **50 Psych** entering the signup form.

---

## Stage 3: Signup Form

### Step 1: Starting Psych
**50** (from Stage 2)

### Step 2: Attention Flow
Form fields encountered top to bottom:
1. Work email
2. Company name
3. Team size (dropdown)
4. Role (dropdown)
5. Phone number (required)
6. Password with complex requirements
7. Submit (no SSO options)

### Step 3: Element Scoring

**+Psych:**
- "'Work email' — fair, this is a B2B tool" (contextually appropriate) → +2
- "Free trial still on the other side of this — I know what I'm trading for" → +3

**-Psych:**
- "Six fields just to start a trial? I'm evaluating three tools today — this is friction I don't have time for" (long-form penalty, -1 to -3 per unnecessary field, compounded by comparative context) → -8
- "Company name — fine, but annoying to type" → -2
- "Team size dropdown — okay, minor" → -2
- "Role dropdown — I have to stop and think about which label fits me" → -3
- "Phone number, REQUIRED?! They're going to have a sales rep call me before I've even seen the product. Hard no." (this is the killer — premature data request, signals aggressive sales motion) → -12
- "Password with complex requirements — another tab I have to manage, and I'll probably fail the first attempt" → -4
- "No 'Continue with Google' / SSO — every other modern B2B tool has this. Why am I creating yet another password?" (absence of expected +Psych element reads as -Psych) → -5
- "No progress indicator, no 'Step 1 of N' — how long is this going to take?" → -3

### Step 4: Tally
```
Starting Psych:   50
Total +Psych:     +5
Total -Psych:    -39
──────────────────────
Stage 3 End:     16
```

**Massive drop. -34 net.** The required phone field alone is catastrophic for this persona — engineers hate sales calls, and requiring a phone number signals "we're going to hound you." In a multi-tool evaluation afternoon, this is the single most likely stage for the user to abandon and go evaluate competitor #2.

Still positive (16), but fragile. Realistically, many in this persona bounce here. Those who push through arrive at onboarding already irritated.

Carry forward: **16 Psych** entering onboarding. Flag: fragile.

---

## Stage 4: Product Onboarding (7-Step Wizard)

### Step 1: Starting Psych
**16** (from Stage 3) — already thin, already annoyed.

### Step 2: Attention Flow
Post-signup wizard, 7 forced steps, ~12 minutes total, no skip:
1. Create a project
2. Invite teammates
3. Configure statuses
4. Set up integrations
5. Pick a template
6. Set notification prefs
7. Take a tour

### Step 3: Element Scoring

**+Psych:**
- "Pick a template — okay, at least that'll give me something to look at" → +3
- "Take a tour — could be useful to see the product" → +2

**-Psych:**
- "Wait, a 7-step wizard BEFORE I can even look at the product? I just wanted to see the Kanban board I saw on the landing page" (setup friction blocking time-to-value) → -10
- "Create a project — I don't even know if I'll use this tool yet, I don't want to name a real project" (forced commitment before value) → -6
- "Invite teammates — absolutely not, I'm the one evaluating. I'm not dragging 4 engineers into a tool I haven't decided on" (this is a major ask on step 2 of a trial) → -10
- "Configure statuses — this is exactly the Jira-style setup tax I was trying to escape" (ironic for a 'Jira alternative') → -8
- "Set up integrations — I haven't even SEEN the product and you want me to connect GitHub and Slack?" (premature high-trust request) → -7
- "Set notification prefs — how would I know what notifications I want from a product I haven't used?" (decision the user isn't equipped to make) → -4
- "12 minutes — I have two other tools to evaluate. This just ate a third of my time." → -8
- "No 'skip for now' — I'm being forced through this" (loss of agency is a massive -Psych trigger) → -8
- "Empty state at the end — no real data, nothing feels alive" (because everything's new and fake) → -4

### Step 4: Tally
```
Starting Psych:   16
Total +Psych:     +5
Total -Psych:    -65
──────────────────────
Stage 4 End:    -44
```

**User bounces mid-wizard.** The funnel breaks here, hard. Stage 4 is where a well-designed trial earns the right to charge money — instead, Taskline is spending Psych, not building it. The persona most likely closes the tab somewhere between "invite teammates" and "set up integrations" and opens a competitor.

Realistically: Stage 5 never happens for this user.

Carry forward (hypothetically, if they somehow push through): **-44 Psych** — already below 0.

---

## Stage 5: Paywall (Day 14)

### Step 1: Starting Psych
Hypothetically, assume the user powered through onboarding out of stubbornness and used the product for 14 days. They'd have built some Psych from actual product use (let's generously credit +30 for two weeks of real value if the product is good). That puts them at around **-14 → +16** entering the paywall. Still thin.

For the walkthrough, assume **Starting Psych: 16**.

### Step 2: Attention Flow
1. Modal appears, blocking access to the app
2. Headline: "Your trial ended. Pick a plan to continue."
3. Three plans: Starter $15/user/mo, Pro $29/user/mo, Enterprise $49/user/mo
4. "All plans include a 14-day money-back guarantee"
5. Credit card required to proceed

### Step 3: Element Scoring

**+Psych:**
- "14-day money-back guarantee — okay, I can bail if needed" → +4
- "Three tiers, clear pricing visible" (transparent, no price shock) → +3
- "Familiar credit card flow" (low payment-method pain) → +2

**-Psych:**
- "The app is LOCKED. I can't even see my own data until I pay" (hard paywall on day 14 is high friction — compare to soft paywalls that keep read access) → -10
- "'Pick a plan to continue' — zero context on which plan fits a 50-person team, no recommendation, no comparison table in the modal" → -6
- "$29/user/mo Pro × ~50 users = ~$1,450/mo. That's a real commitment and I don't see annual framing to soften it" → -10
- "No annual discount shown — every B2B tool shows 'save 20% annual' — is this more expensive than it needs to be?" (absence of expected +Psych element) → -5
- "Credit card required — not 'start annual contract', not 'talk to sales for team plans' — just give us your card right now" → -6
- "No value summary at the moment of payment — no 'here's what you accomplished in the trial, here's what you'll keep'" (missed opportunity) → -4
- "No peer logos or social proof next to the plans — 'who else pays this much for this?'" → -3
- "Inherent pain of spending money" (always present at payment) → -8

### Step 4: Tally
```
Starting Psych:   16
Total +Psych:     +9
Total -Psych:    -52
──────────────────────
Stage 5 End:    -27
```

**Does not convert.** Even with a generous 14-day product-usage bonus, the paywall is too abrupt and too expensive-feeling without annual framing or a plan recommendation. A hard modal that locks the whole app compounds the pain. The money-back guarantee helps, but it's not enough alone.

---

## Full Waterfall

```
Stage 1 (Awareness):    Start  0  → End  50   (+50 net)
Stage 2 (Landing):      Start 50  → End  50   ( 0 net)    ← wash
Stage 3 (Signup form):  Start 50  → End  16   (-34 net)   ← bleeding
Stage 4 (Onboarding):   Start 16  → End -44   (-60 net)   ← BROKEN
Stage 5 (Paywall):      Start 16* → End -27   (-43 net)   ← bleeding
───────────────────────────────────────────────────────
Final:  User does not reach Stage 5. Bounces mid-Stage 4.
        If they did reach Stage 5, they'd still fail to convert.
```

*Stage 5 starting Psych assumes a hypothetical recovery through product usage, since the real carry-forward from Stage 4 is negative.

---

## Where You're Bleeding — Ranked

### 1. Stage 4 Onboarding (-60 Psych). This is the hemorrhage.
A 7-step, 12-minute, no-skip wizard that blocks time-to-value is the single biggest killer in the funnel. For an engineer evaluating 3 tools in an afternoon, you're asking for 1/3 of their total evaluation budget before they've even seen the product work. The "invite teammates" and "set up integrations" steps are especially bad — high-trust asks made before any trust has been earned. This is also wildly off-brand for a "Jira alternative for small teams" — the whole point of that positioning is escaping setup tax.

### 2. Stage 3 Signup Form (-34 Psych). Required phone number is the single worst field.
Engineers evaluating B2B tools associate "required phone number" with "sales rep will call me within 10 minutes." For this persona specifically, that's a bounce trigger. Combined with no SSO and 6 total fields, the form reads as "we want to qualify you for sales" rather than "we want you to try the product." That's the wrong posture for a PLG funnel.

### 3. Stage 5 Paywall (-43 Psych). Hard modal + no annual framing + no plan recommendation.
The paywall isn't the worst stage in absolute drop, but it's the worst at what it's trying to do (earn money). A locked-out app, no annual discount to make the commitment feel smart, no guidance on which tier fits a 50-person team, and an immediate credit-card ask is a triple-friction moment.

### 4. Stage 2 Landing Page (0 net). Not bleeding, but not helping.
Landing page should be building a Psych surplus to survive the friction downstream. Instead it's neutral. The three stock-photo testimonials actively hurt trust, and the 4-second load time on a "modern" product is a credibility signal. Headline is vague. This is the reservoir that should be feeding the whole funnel — it's dry.

---

## What To Fix First (Ordered by Expected Psych Impact)

### Quick wins (reduce -Psych) — do these this week

1. **Make phone number optional, or kill it entirely.** Single highest-ROI change in the entire funnel. Projected recovery: +10 to +12 Psych at Stage 3.
2. **Add SSO: "Continue with Google" and "Continue with Microsoft."** Collapses half the form for most users. Projected recovery: +5 to +8 Psych at Stage 3.
3. **Add a prominent "Skip for now" button to every onboarding step** (or better: kill the wizard entirely and drop users into a pre-populated demo workspace). Projected recovery: +15 to +25 Psych at Stage 4.
4. **Replace the stock-photo testimonials** with either real customer photos + named quotes, or just delete them and lean harder on the 6 peer logos. Fake-looking testimonials are worse than no testimonials. Projected recovery: +7 at Stage 2.
5. **Fix the 4-second page load.** Recovery: +5 to +8 at Stage 2.
6. **Soften the paywall.** Keep read-only access after trial ends, put the upgrade prompt inline rather than as a blocking modal. Recovery: +8 to +10 at Stage 5.

### Psych boosters (add +Psych) — do these this month

1. **Demo workspace pre-populated with sample data.** Let the user see a working Kanban board in 10 seconds, not 12 minutes. This is Airbnb's earnings-calculator move applied to B2B SaaS — show value before asking for effort. Projected gain: +15 to +20 at Stage 4.
2. **Add annual pricing with visible discount.** "Save 20% annual" or "2 months free" reframes the payment decision as smart-shopper rather than expensive-commitment. Projected gain: +5 to +8 at Stage 5.
3. **Add a plan recommender in the paywall.** "Based on your team size (50), we recommend Pro." Removes decision paralysis. Projected gain: +4 to +6 at Stage 5.
4. **Tighten the headline.** "Modern task tracking for engineers" is a feature. Try a benefit: "Ship faster than Jira. Setup in 60 seconds." or specific: "Task tracking your engineers will actually use." Projected gain: +4 at Stage 2.
5. **Add a specific-number trust signal on the landing page.** "Used by 3,200+ engineering teams" or "Teams ship 24% more stories per sprint." Numbers beat adjectives. Projected gain: +4 at Stage 2.
6. **Value summary at the paywall.** "In your trial, your team created 47 tasks, completed 31, and shipped 2 sprints. Keep your data and your momentum." Remind them what they'd lose. Projected gain: +4 to +6 at Stage 5.

---

## Bottom Line

**The funnel is broken at Stage 4.** Your persona is almost certainly bouncing during the 7-step onboarding wizard, before they ever experience the product you're trying to sell them. Stage 3 is the second-worst stage and compounds the damage. Fix onboarding first (kill the wizard, add "skip for now," ship a pre-populated demo workspace). Fix the form second (kill required phone, add SSO). Everything else is a distant third.

**Final Psych for this persona as currently designed: -27 to -44 (does not convert).**

Do the top three quick wins and this same persona probably lands at +15 to +25 at the paywall — fragile but converting. Add the demo-workspace Psych booster and you're at +30 to +40, with real margin.
