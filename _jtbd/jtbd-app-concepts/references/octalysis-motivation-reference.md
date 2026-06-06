# Octalysis Motivation Design Reference

Reference material for analyzing and strengthening the motivational design of app concepts. Based on Yu-kai Chou's Octalysis Framework from *Actionable Gamification: Beyond Points, Badges, and Leaderboards*.

## The 8 Core Drives

Every human action is driven by one or more of these 8 Core Drives. If none are present behind a desired action, there is zero motivation and no behavior occurs.

| # | Core Drive | Description | Hat | Brain |
|---|-----------|-------------|-----|-------|
| 1 | Epic Meaning & Calling | Believing you're part of something greater than yourself | White Hat | — |
| 2 | Development & Accomplishment | Growing, overcoming challenges, feeling competent | White Hat | Left (Extrinsic) |
| 3 | Empowerment of Creativity & Feedback | Devising strategies, experimenting, seeing results | White Hat | Right (Intrinsic) |
| 4 | Ownership & Possession | Feeling something is yours, wanting to improve it | Dual | Left (Extrinsic) |
| 5 | Social Influence & Relatedness | Mentorship, competition, belonging, envy | Dual | Right (Intrinsic) |
| 6 | Scarcity & Impatience | Wanting what's rare, exclusive, or unavailable | Black Hat | Left (Extrinsic) |
| 7 | Unpredictability & Curiosity | Not knowing what happens next | Black Hat | Right (Intrinsic) |
| 8 | Loss & Avoidance | Fear of losing progress, missing opportunities | Black Hat | — |

### How to Score

1. Rate each Core Drive 0–10 for how strongly the concept activates it
2. Square each score and sum for Octalysis Score (theoretical max 800)
3. Scores below 150 indicate weak motivational design
4. Concentration in a few drives (two CDs at 9 = 162) beats even distribution (all 8 at 1 = 8)
5. The easiest gains come from adding a completely absent Core Drive (0→2) rather than incrementing a strong one (8→9)

---

## White Hat vs. Black Hat

**White Hat (CDs 1, 2, 3):** Users feel empowered, fulfilled, in control. Creates long-term satisfaction but no urgency. Users intend to act but procrastinate.

**Black Hat (CDs 6, 7, 8):** Users feel urgency, obsession, anxiety. Drives immediate action but causes burnout. Users act now but feel drained.

**Dual-natured (CDs 4, 5):** Can be either depending on context. Ownership feels good until possessions "own you." Social bonds are positive until peer pressure becomes destructive.

### Design Pattern: White Hat → Black Hat → White Hat

1. Build comfort and interest with White Hat (onboarding)
2. Apply Black Hat at the conversion moment for urgency
3. Immediately return to White Hat to eliminate buyer's remorse

**Rule:** White Hat as the foundation, Black Hat deployed surgically at conversion moments. If a concept is all Black Hat, it will burn users out. If all White Hat, users will procrastinate.

---

## Left Brain (Extrinsic) vs. Right Brain (Intrinsic)

| Left Brain (Extrinsic) | Right Brain (Intrinsic) |
|---|---|
| CD2: Accomplishment | CD3: Creativity & Feedback |
| CD4: Ownership | CD5: Social Influence |
| CD6: Scarcity | CD7: Unpredictability |

**Intrinsic Motivation Test:** "If the goal/reward were removed, would the person still do it?"

**Overjustification Effect:** Extrinsic rewards can destroy pre-existing intrinsic motivation. When rewards stop, motivation drops *below* the original baseline.

**Transition path:** Extrinsic Rewards (Discovery) → Intrinsic Rewards (Scaffolding) → Intrinsic Motivation (Endgame). Products stuck on extrinsic rewards will see engagement plateau and decline.

---

## The 4 Experience Phases

Each phase requires different Core Drives. Analyze them separately. If any phase has zero Core Drives present, users drop out there.

| Phase | Question | Primary Core Drives |
|-------|----------|-------------------|
| **Discovery** | Why would someone try this? | CD7 (curiosity), CD1 (meaning), CD5 (friend recommended) |
| **Onboarding** | How do they learn the rules? | CD2 (feel smart early), CD3 (first choices), CD1 (narrative) |
| **Scaffolding** | What keeps them coming back? | CD5 (social bonds), CD6 (scarcity), CD4 (accumulation), CD3 (creativity) |
| **Endgame** | Why do veterans stay? | CD8 (too much to lose), CD3 (creative mastery), CD5 (deep relationships), CD1 (legacy) |

**Most common failure:** Strong Onboarding but hollow Scaffolding. Users complete setup, then the product sits idle.

---

## Evergreen Mechanics (CD3)

Systems where user creativity provides infinite replayability. The user's mind becomes the content engine.

**Test:** "Can the user engage with this system indefinitely without the designer adding new content?"

**How to design for it:**
- Look for opportunities where users can experiment, create combinations, and see results
- Design constraints that channel creativity rather than blocking it
- Ensure fast feedback loops — creativity without feedback is demotivating
- Meaningful Choices with genuine tradeoffs are the core mechanic

If a product requires constant content updates to retain users, it lacks Evergreen Mechanics.

---

## Key Game Techniques by Core Drive

Use these to strengthen weak Core Drives in a concept. Select techniques that fit the concept's mechanisms and persona context — do not add techniques that lack outcome traceability.

### CD1: Epic Meaning & Calling
| Technique | Description |
|-----------|-------------|
| Narrative | Story that contextualizes user participation |
| Beginner's Luck | Early rare win makes users feel "chosen" |
| Elitism | Prideful group identities that compete |
| Humanity Hero | Product tied to charitable cause |

### CD2: Development & Accomplishment
| Technique | Description |
|-----------|-------------|
| Status Points | Points for keeping score (not exchange) |
| Achievement Symbols | Badges reflecting genuine achievement, not participation |
| Leaderboards | Show user in middle; use groups, weekly resets, friend comparisons |
| Progress Bar | Visual progress toward a meaningful goal |
| Glowing Choice | Visual guidance to next action |

### CD3: Empowerment of Creativity & Feedback
| Technique | Description |
|-----------|-------------|
| Meaningful Choices | Multiple viable strategies with genuine tradeoffs |
| Milestone Unlock | New capabilities revealed at milestones |
| Boosters | Temporary power-ups that redirect behavior |
| Choice Perception | Feeling of choice even if one option is clearly best |

### CD4: Ownership & Possession
| Technique | Description |
|-----------|-------------|
| Build-From-Scratch | Users create from nothing (IKEA Effect) |
| Collection Sets | Themed pieces to collect; value is in completion |
| Exchangeable Points | Points with strategic spend/trade value |
| The Alfred Effect | System learns preferences → switching costs |

### CD5: Social Influence & Relatedness
| Technique | Description |
|-----------|-------------|
| Conformity Anchors | Peer comparison with positive reinforcement |
| Group Quests | Collective action for individual reward |
| Social Treasures | Rewards only others can give you |

### CD6: Scarcity & Impatience
| Technique | Description |
|-----------|-------------|
| Appointment Dynamics | Recurring schedules that train habitual behavior |
| Torture Breaks | Forced pauses that create obsessive anticipation |
| Evolved UI | Features unlock as users demonstrate mastery |
| Anchored Juxtaposition | Pay money OR complete desired actions |

### CD7: Unpredictability & Curiosity
| Technique | Description |
|-----------|-------------|
| Mystery Box | Expected trigger, unknown reward |
| Easter Eggs | Unexpected trigger, unexpected reward |
| Rolling Rewards | Somebody must win each period |

### CD8: Loss & Avoidance
| Technique | Description |
|-----------|-------------|
| FOMO Punch | Makes inaction feel like a loss |
| Rightful Heritage | Users feel they already earned something → threatened loss |
| Evanescent Opportunities | Limited-time with countdown timers |
| Sunk Cost Prison | Accumulated investment prevents leaving (use sparingly — Black Hat) |

---

## Mapping Core Drives to Emotional Jobs

When the job map includes emotional and social jobs, each maps to one or more Core Drives:

| Emotional Job Pattern | Primary Core Drive |
|----------------------|-------------------|
| Feel in control, autonomous | CD3 (Empowerment) |
| Feel competent, progressing | CD2 (Accomplishment) |
| Feel part of something meaningful | CD1 (Epic Meaning) |
| Feel connected, belonging | CD5 (Social Influence) |
| Feel ownership, investment | CD4 (Ownership) |
| Avoid missing out | CD8 (Loss & Avoidance) |
| Feel curious, surprised | CD7 (Unpredictability) |
| Feel exclusive, special | CD6 (Scarcity) |
| Avoid embarrassment, judgment | CD8 + CD5 |
| Feel proud of achievement | CD2 + CD1 |

## Source

Chou, Y. (2015). *Actionable Gamification: Beyond Points, Badges, and Leaderboards*. Octalysis Media.
