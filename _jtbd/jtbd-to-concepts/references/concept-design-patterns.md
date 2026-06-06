# Concept Design Patterns Reference

Reference material for the Mobile App Concept Generator skill, covering solution mechanism patterns, core loop design, and concept evaluation approaches.

## Solution Mechanism Patterns

Common patterns for how mobile apps address underserved outcomes. Use these as inspiration, not as a prescriptive menu. Every mechanism must be justified by specific underserved outcomes.

### Friction Ramp

**Pattern**: Gradually increase friction on undesired behavior rather than blocking it abruptly.

**How it works**: The app introduces escalating resistance over a defined period — first gentle nudges, then reduced functionality, then mode transitions. Users retain control at every stage but face progressively higher activation energy to continue the undesired behavior.

**Best for outcomes related to**: Behavioral transitions, stopping behaviors, time management, self-regulation

**Anti-pattern to avoid**: Hard blocks that feel punitive. Users uninstall apps that feel controlling.

**Outcome types served**: "Minimize the time it takes to...", "Reduce the likelihood of...", "Minimize the number of decisions required to..."

---

### Replacement Activity

**Pattern**: Offer a lower-stimulation alternative activity that satisfies the same underlying need.

**How it works**: Instead of removing the behavior, the app substitutes a more beneficial activity that scratches the same itch (boredom, decompression, entertainment). The replacement must be equally low-friction and immediately accessible.

**Best for outcomes related to**: Need satisfaction, transition activities, engagement redirection

**Key constraint**: The replacement must have equal or lower activation energy than the behavior it replaces. If scrolling takes zero effort and the replacement takes setup, the replacement loses.

**Outcome types served**: "Minimize the effort required to...", "Maximize the likelihood that..."

---

### Progressive Disclosure

**Pattern**: Reveal information or capabilities gradually based on user readiness.

**How it works**: The app starts with a minimal interface and expands functionality as the user demonstrates engagement or reaches certain milestones. Reduces cognitive load at the moment of highest decision fatigue.

**Best for outcomes related to**: Decision reduction, cognitive load management, onboarding

**Outcome types served**: "Minimize the number of...", "Reduce the effort required to...", "Minimize the time it takes to..."

---

### Commitment Device

**Pattern**: Let users pre-commit to behavior when willpower is high, enforced when willpower is low.

**How it works**: The app captures user intentions during a rational moment (e.g., morning planning) and uses those commitments as defaults, reminders, or constraints at the moment of temptation. The key insight: separate the decision from the execution.

**Best for outcomes related to**: Consistency, follow-through, intention-behavior gap

**Anti-pattern to avoid**: Commitments that feel like punishments when triggered. The commitment should feel like "past-me helping present-me," not "past-me trapping present-me."

**Outcome types served**: "Minimize the likelihood that...", "Maximize the frequency of...", "Reduce the number of times..."

---

### Environmental Design

**Pattern**: Modify the digital environment to support desired behavior by changing defaults, layouts, or availability.

**How it works**: The app alters the phone's interface — screen appearance, app availability, notification behavior, content type — to create an environment that naturally supports the desired behavior. Users don't resist the environment; they flow with it.

**Best for outcomes related to**: Context-appropriate behavior, environmental triggers, default optimization

**Outcome types served**: "Minimize the likelihood of encountering...", "Reduce the number of distractions...", "Maximize the degree to which the environment supports..."

---

### Feedback Loop

**Pattern**: Provide timely, specific feedback that connects behavior to outcomes.

**How it works**: The app measures behavior and shows the user concrete data about the relationship between their actions and results. The feedback must be close in time (same night or next morning, not weekly), specific (not "you used your phone too much" but "you scrolled 47 minutes and fell asleep 38 minutes later than your target"), and actionable.

**Best for outcomes related to**: Self-awareness, behavior-outcome correlation, progress tracking

**Key constraint**: Feedback must avoid shaming. Frame as neutral data ("here's what happened") not judgment ("you failed").

**Outcome types served**: "Minimize the time it takes to determine...", "Maximize the accuracy of...", "Reduce the likelihood of repeating..."

---

### Social Scaffolding

**Pattern**: Use social connections to support behavior change without surveillance.

**How it works**: The app connects users with peers pursuing similar goals, enabling shared commitment, encouragement, and gentle accountability. Works through opt-in visibility (sharing progress by choice), not mandatory tracking.

**Best for outcomes related to**: Motivation, accountability, social identity

**Anti-pattern to avoid**: Leaderboards and competitive mechanics that create shame. Social pressure should feel supportive, not surveilling.

**Outcome types served**: "Maximize the likelihood of maintaining...", "Increase the degree of accountability..."

---

### Ritual Builder

**Pattern**: Help users construct and maintain a repeating sequence of micro-actions that becomes automatic over time.

**How it works**: The app guides users through a short, consistent sequence (3-7 steps, <10 minutes) that eventually becomes a self-sustaining habit. The sequence starts prescriptive and becomes flexible as the habit strengthens. Each step is individually low-effort.

**Best for outcomes related to**: Routine formation, consistency, behavioral transitions

**Key constraint**: The ritual must fit within the existing behavioral context. A bedtime ritual that requires being at a desk fails because the user is in bed.

**Outcome types served**: "Minimize the effort required to initiate...", "Maximize the consistency of...", "Reduce the number of decisions required to start..."

## Core Loop Design

### The Hook Model (Nir Eyal, adapted)

```
Trigger → Action → Variable Reward → Investment
```

#### Trigger Design

**External triggers** (app-initiated):
- Time-based notifications aligned with the job's natural frequency
- Context-aware triggers (location, device state, time of day)
- Social triggers (friend activity, shared goals)

**Internal triggers** (user-initiated):
- Emotional states the persona experiences at the job's moment (boredom, anxiety, fatigue)
- Routine anchors (getting into bed, finishing dinner, alarm going off)
- Pain triggers (realizing they've been scrolling, feeling tired)

**Rules for triggers:**
- The trigger must arrive BEFORE the competing behavior starts (if the user is already scrolling, a trigger to stop is a hard sell)
- External triggers should transition to internal triggers over time (the app trains the habit, then the habit self-sustains)
- Never more than one trigger per session — repeated triggers become noise

#### Action Design

The action must be:
- **Simpler than the competing behavior** — if scrolling requires zero decisions, the app's action must require zero or one decision
- **Immediate** — no loading, no multi-step setup
- **Aligned with physical context** — if the user is lying in bed holding a phone with one hand, the action must work one-handed

#### Variable Reward Types

| Reward type | Description | Example |
|-------------|------------|---------|
| **Reward of the tribe** | Social validation, belonging | "Your sleep buddy also hit their goal tonight" |
| **Reward of the hunt** | Information, achievement, completion | "You've slept 7+ hours 5 days this week — your longest streak" |
| **Reward of the self** | Mastery, competence, control | "Your sleep quality score improved 12% this week" |

**Rules:**
- Variable means the specific reward varies session to session (not the same message every night)
- The reward must connect to an emotional job from the job map
- Avoid extrinsic rewards (points, badges) as primary motivators — they decay. Use intrinsic rewards (progress, insight, self-knowledge)

#### Investment Design

Investments make the product more valuable over time:
- **Data investment**: Personal sleep data that becomes more valuable the longer the user contributes
- **Customization investment**: Personalized routines, preferences, calibrated recommendations
- **Social investment**: Friends added, accountability partners, shared goals
- **Content investment**: Saved content (sleep stories, playlists), completed programs
- **Identity investment**: Streak records, self-concept as "someone who prioritizes sleep"

**Rule**: The investment must create a switching cost that competing products (including scrolling) can't match.

## Concept Differentiation Strategies

### Strategy-Based Differentiation

| Concept | Strategy | Trade-off |
|---------|----------|-----------|
| Premium | Differentiated | More features, higher outcome coverage, subscription-priced |
| Essential | Dominant | Core outcomes addressed better AND free/cheaper than alternatives |
| Lite | Disruptive | One cluster only, zero-config, free — just works |

### Scope-Based Differentiation

| Concept | Scope | Trade-off |
|---------|-------|-----------|
| Focused | Core job only | Deep on one thing, simple UX, fast to build |
| Extended | Core + 2-3 related jobs | Broader value, more complex, platform potential |
| Ecosystem | Core + related + consumption chain | Full lifecycle, high retention, long build time |

### Intervention-Based Differentiation

| Concept | Model | Trade-off |
|---------|-------|-----------|
| Proactive | App initiates (notifications, auto-transitions) | Higher engagement, risk of being annoying |
| Reactive | User initiates (opens app when ready) | Lower engagement, but feels more autonomous |
| Ambient | Always-on background (no explicit interaction) | Lowest friction, but limited to environmental mechanisms |

## Risk Assessment Framework

### Adoption Risk Factors

| Factor | Lower risk | Higher risk |
|--------|-----------|-------------|
| Activation energy | One tap to start | Multi-step setup required |
| Value demonstration | Immediate benefit on first use | Benefit emerges after days/weeks |
| Behavior change required | Works with existing behavior | Requires new behavior |
| Competition for moment | No other app owns this moment | Strong incumbent (TikTok, Instagram) |
| Permission requirements | No special permissions | Needs accessibility access, screen time API, notifications |

### Retention Risk Factors

| Factor | Lower risk | Higher risk |
|--------|-----------|-------------|
| Frequency | Daily use (habit zone) | Weekly or less |
| Core loop strength | Variable reward, growing investment | Same experience every time |
| Progress visibility | Clear before/after signal | Ambiguous improvement |
| Social reinforcement | Friends also use it | Solo experience |
| Competing behavior | Gets easier to beat over time | Competing behavior also evolves |

### Execution Risk Factors

| Factor | Lower risk | Higher risk |
|--------|-----------|-------------|
| Platform APIs | Standard APIs | Restricted/undocumented APIs (Screen Time, DND) |
| Content needs | Content-free or user-generated | Requires editorial content (sleep stories, guides) |
| ML/personalization | Rule-based logic sufficient | Needs trained models for core functionality |
| Cross-platform | iOS-first viable | Must be iOS + Android from day one |
| Backend requirements | Local-first / simple sync | Real-time social features, complex data pipeline |

## Screen Description Guidelines

### Level of Detail

Describe screens at the **content and interaction** level, not pixel-level design:

**Too vague**: "A settings screen"
**Too detailed**: "A 375x812px screen with a navigation bar at y=44, containing a UITableView with..."
**Right level**: "A configuration screen showing the user's target bedtime (editable), wind-down duration (slider, 15-60 min), and which apps to include in the gradual restriction list. A toggle at the top enables/disables the entire routine. The bottom shows a preview of what tonight's wind-down timeline will look like."

### Essential Screen Set

Every concept should include screens covering:

1. **First launch / onboarding** — addresses consumption chain outcomes (discover, evaluate, onboard)
2. **Daily/nightly trigger** — the moment the app activates the core loop
3. **Core action** — the primary interaction the user performs
4. **Feedback / reward** — what the user sees after the action (progress, data, encouragement)
5. **Progress over time** — longitudinal view showing behavior-outcome correlation
6. **Configuration** — user control over the experience (addresses autonomy-related outcomes)

### Context Considerations

Screens used in specific contexts should reflect those constraints:
- **Bedtime screens**: Dark theme, large text, minimal interaction, no stimulating colors
- **Morning screens**: Can be richer — user is alert, has more cognitive capacity
- **Notification screens**: Must deliver value in 1-2 lines — no tap required for basic message
- **Onboarding screens**: Must prove value within 60 seconds — delay gratification and users leave

## Source

Core loop model adapted from: Eyal, N. (2014). *Hooked: How to Build Habit-Forming Products*.
ODI solution ideation approach from: Ulwick, A. W. (2016). *Jobs to Be Done: Theory to Practice*, Chapter 6 (Step 10).
