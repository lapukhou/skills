# Psych Framework Analysis Examples

Worked examples demonstrating the 4-step Psych methodology applied to real products.

## Example 1: Match.com Homepage

**Context**: Dating site homepage evaluated for users arriving via Google Search.

### Step 1: Starting Psych

Users arriving via Google Search for dating are high-intent — they explicitly searched for a dating solution.

**Starting Psych: 50** (high intent, intrinsic motivation)

Alternative starting points:
- Banner ad click: ~30 (low intent, external trigger)
- Friend referral: ~50 (low intent but high social validation)

### Step 2: Attention Flow (Top-Left → Bottom-Right)

Elements encountered in order:
1. Logo
2. Photos of attractive singles
3. "#1 in dates, relationships and marriages" tagline
4. Demographic form (gender, age range, zipcode)
5. "View Photos" CTA button

### Step 3: Element Scoring

**+Psych elements:**
| Element | User reaction | Score |
|---------|--------------|-------|
| Photos of singles | "These people look attractive!" | +10 |
| "#1" tagline | "They're #1? And I can get dates/relationships/marriages?" | +3 |
| Smart default | "I like that it defaults to Woman seeking Man" | +3 |
| CTA button | "Nice, can't wait to View Photos" | +8 |

**-Psych elements:**
| Element | User reaction | Score |
|---------|--------------|-------|
| Age range field | "Hrm, what age am I looking for?" | -5 |
| Zipcode field | "Why do they need my zipcode? Argh, keyboard..." | -10 |

### Step 4: Tally

```
Starting Psych:   50
Total +Psych:     +24 (10+3+3+8)
Total -Psych:     -15 (-5-10)
─────────────────────────────
Final Psych:      59
Verdict:          CONVERTS (comfortable margin)
```

### Key Takeaways
- Match.com front-loads emotional triggers (attractive photos) before friction (form)
- The CTA "View Photos" is +Psych because it promises exactly what the user wants
- The zipcode field is the biggest -Psych element — consider geolocation API to auto-detect
- Smart defaults (pre-selected gender preference) reduce cognitive load

---

## Example 2: Airbnb Host Signup

**Context**: Airbnb's "Become a Host" landing page for potential hosts.

### Step 1: Starting Psych

A person considering hosting on Airbnb arrives with mixed emotions:
- Heard stories about making good money → +20
- Heard about it being lots of work or negative stories → -10

**Starting Psych: ~45** (net positive, curious but has doubts)

### Step 2: Attention Flow (Top-Left → Bottom-Right)

**Above the fold:**
1. Logo (familiar brand)
2. "Earn money" value proposition headline
3. Interactive earnings calculator
4. "Weekly Average" box with impressive dollar amount

**Below the fold:**
5. Tactical instructions (how Airbnb works)
6. Safety and security details (host protection insurance, $1M guarantee)
7. Social proof video (diverse hosts sharing success stories)

### Step 3: Element Scoring

**+Psych elements:**
| Element | User reaction | Score |
|---------|--------------|-------|
| "Earn money" headline | "Earn money? Yes please." | +10 |
| Hosting options variety | "I can rent a place, room, or couch? There's something for me." | +5 |
| Earnings calculator | "$741 weekly average... higher than I thought." | +10 |
| Protection guarantee | "Host insurance, and $1M guarantee... ok phew." | +4 |
| Host testimonial video | "Real people like me are succeeding at this." | +5 |
| How it works section | "Oh, it's simpler than I thought." | +3 |

**-Psych elements:**
| Element | User reaction | Score |
|---------|--------------|-------|
| Requires login to continue | "I have to create an account already?" | -5 |
| Implied complexity | "Setting up a listing sounds like a lot of work..." | -3 |

### Step 4: Tally

```
Starting Psych:   45
Total +Psych:     +37 (10+5+10+4+5+3)
Total -Psych:     -8 (-5-3)
─────────────────────────────
Final Psych:      74
Verdict:          CONVERTS (strong margin)
```

### Key Takeaways
- Airbnb deliberately overloads the page with +Psych because subsequent steps (account creation, listing setup) are very high friction
- The earnings calculator is brilliant — interactive, personalized, and delivers a specific dollar amount
- Safety/insurance info reduces doubt without reducing excitement
- Social proof via video is more powerful than text testimonials
- The strategy: build a massive Psych surplus to survive the friction of multi-step setup

---

## Analysis Template

Use this template when conducting your own Psych analysis:

```markdown
## Psych Analysis: [Product/Page Name]

### Context
- Product: [what it is]
- Page/screen: [which page]
- Target user: [who they are]
- Primary traffic source: [how they arrive]

### Step 1: Starting Psych
[Traffic source] → Starting Psych: [N]
Reasoning: [why this score]

### Step 2: Attention Flow
Elements in order:
1. [element]
2. [element]
...

### Step 3: Element Scoring

+Psych:
- "[reaction]" → +N
- "[reaction]" → +N

-Psych:
- "[reaction]" → -N
- "[reaction]" → -N

### Step 4: Tally
Starting Psych:   [N]
Total +Psych:     [+N]
Total -Psych:     [-N]
─────────────────────────
Final Psych:      [N]
Verdict:          [CONVERTS / BOUNCES]

### Recommendations

**Quick wins (reduce -Psych):**
1. [recommendation]
2. [recommendation]

**Psych boosters (increase +Psych):**
1. [recommendation]
2. [recommendation]
```
