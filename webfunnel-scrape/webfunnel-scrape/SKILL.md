---
name: webfunnel-scrape
description: Navigate through multi-step web funnels (quizzes, onboarding flows, signup wizards) and capture full-page screenshots at each step. Use when the user asks to scrape a funnel, capture funnel screenshots, navigate through a quiz flow, or walk through an onboarding flow. Also trigger when user says "scrape funnel", "screenshot funnel", "walk through funnel", or provides a URL with instructions to capture each step.
allowed-tools: Bash(playwright-cli:*)
---

# Web Funnel Scraper — playwright-cli Skill

Automate navigation through multi-step web funnels (quizzes, onboarding, signup wizards) using `playwright-cli` snapshots for reliable CTA and option identification, capturing full-page screenshots at each step.

## Why playwright-cli over heuristics/vision

- **Accessibility snapshots** give you the full page structure with text content and element refs (e.g., `e15`)
- **Precise clicking** via refs — no coordinate guessing, no fragile CSS selectors
- **You (Claude) reason** about the page — far more reliable than hardcoded text patterns or LLM vision coordinate guessing

## Setup

Set this alias at the start of every session by finding `playwright-cli` on the system PATH:

```bash
PCLI="$(which playwright-cli)"
```

If `which` returns nothing, try these fallback locations in order:
1. `/opt/homebrew/bin/playwright-cli`
2. `npx playwright-cli`

## Workflow

### 1. Parse user input

Extract from the user's request:
- **url** — the funnel start URL (required)
- **name** — a short funnel name for the output folder (default: domain name)
- **max_steps** — maximum steps to capture (default: 60)
- **device** — "iphone" or "desktop" (default: "iphone")

### 2. Open browser and configure viewport

```bash
# Open browser
$PCLI open "<url>"

# Set iPhone viewport (402x874 CSS pixels — iPhone 17 equivalent)
$PCLI resize 402 874
```

For desktop mode, skip the resize.

### 3. Create output directory

```bash
mkdir -p output/<name>_$(date +%Y%m%d_%H%M%S)
```

Store the output directory path in a variable for later use.

### 4. Navigate the funnel — step loop

For each step (1 to max_steps):

#### a. Wait for page stability
```bash
# Brief pause for page to settle after navigation
sleep 1
```

#### b. Take snapshot FIRST (before screenshotting)
```bash
$PCLI snapshot
```

Read the snapshot output carefully. It contains the accessibility tree with element refs.

#### c. Dismiss cookie/consent banners BEFORE screenshotting

**IMPORTANT: Never screenshot a page that has a cookie/consent banner visible.** Always check the snapshot for banners first and dismiss them before capturing.

Look for these patterns in the snapshot:
- `dialog "Privacy"`, `region "Cookie banner"`, or similar cookie/consent containers
- Buttons like "Accept All Cookies", "Accept All", "Accept", "Got it", "OK", "Agree", "Reject All"
- Any overlay/modal related to cookies, privacy, or consent

If a banner is found:
```bash
# Dismiss the banner
$PCLI click <accept_button_ref>
sleep 1
# Re-snapshot to confirm banner is gone
$PCLI snapshot
```

Only proceed to screenshot after the banner is dismissed and the page is clean.

#### d. Capture full-page screenshot (banner-free)
```bash
$PCLI screenshot --full-page --filename=<output_dir>/step_<NNN>.png
```

Use zero-padded step numbers: `step_001.png`, `step_002.png`, etc.

#### e. Identify the action

Analyze the snapshot to determine the page type and action:

**Page types and actions (priority order):**

1. **Funnel end** — Stop if you see any of these:
   - Email/signup input fields (`input[type=email]`, sign-up forms)
   - Paywall, pricing, checkout, payment, or subscription content
   - No clickable forward actions remain
   - Action: **stop the loop**

2. **Quiz/survey page** — Has selectable options (radio buttons, checkboxes, option cards):
   - Pick the **first available option** by clicking its ref
   - Then look for a CTA button and click it too (if present)
   - Action: **click option ref**, then **click CTA ref** (if exists)

3. **Informational/interstitial page** — Has a CTA button but no quiz options:
   - Find the primary CTA button (Continue, Next, Start, Get Started, Begin, Let's Go, Try, etc.)
   - Action: **click CTA ref**

**CTA identification rules:**
- Look for buttons or links with forward-progressing text: "Continue", "Next", "Start", "Get Started", "Begin", "Let's Go", "Try", "Get My Plan", "See Results", etc.
- The CTA is usually the most prominent/primary button — often at the bottom of the content
- **Exclude** these from CTA consideration: close/X buttons, back buttons, skip buttons, navigation menu items, social links, footer links
- If multiple potential CTAs exist, prefer the one with forward-progressing text over generic ones

**Quiz option identification rules:**
- Look for radio buttons, checkboxes, selectable cards, or list items that represent choices
- These are usually in a group with similar structure
- Pick the **first** option in the group
- After selecting an option, the page may reveal a CTA — snapshot again if needed

#### e. Execute the action
```bash
# Click a quiz option
$PCLI click <option_ref>
# Wait for UI to update
sleep 0.5

# Click the CTA button
$PCLI click <cta_ref>
```

#### f. Stall detection

Track whether actions are being taken and whether the URL is changing:
- If **2 consecutive steps** produce no action and the URL hasn't changed → funnel is complete, stop
- If the URL changes without explicit action (auto-redirect), continue normally

### 5. Close browser
```bash
$PCLI close
```

### 6. Report results

After completion, tell the user:
- How many steps were captured
- Where screenshots are saved
- Whether the funnel ended naturally (end detected) or hit max steps

## Snapshot analysis tips

A snapshot looks like this:
```
- button "Accept All Cookies" [ref=e5]
- heading "What is your goal?" [level=2]
- list:
  - listitem:
    - button "Lose weight" [ref=e12]
  - listitem:
    - button "Build muscle" [ref=e13]
  - listitem:
    - button "Stay fit" [ref=e14]
- button "Continue" [ref=e20]
```

From this snapshot:
- **Cookie banner**: click `e5` to dismiss, then re-snapshot — **do NOT screenshot until banner is gone**
- **Quiz options**: `e12`, `e13`, `e14` — pick the first one (`e12`)
- **CTA**: `e20` ("Continue")
- **Action sequence**: `click e5` → `snapshot` → `screenshot` (now clean) → `click e12` → `click e20`

## Handling edge cases

- **Overlays/modals**: If a modal blocks the page, dismiss it first (look for close/X buttons or "Got it" type buttons), then re-snapshot
- **Scrolling required**: If the CTA is not in the snapshot, try scrolling: `$PCLI run-code "async page => await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight))"`
- **Loading states**: If the snapshot shows a loading spinner, wait and re-snapshot: `sleep 2` then `$PCLI snapshot`
- **Multiple pages/tabs**: Stick to the main tab. If a new tab opens, switch back
- **Iframes**: If key content is in an iframe, note this and try `$PCLI eval "document.querySelector('iframe')?.src"` to see if you can navigate to it directly

## Example session

```bash
PCLI="$(which playwright-cli)"
OUTPUT="output/betterme_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUTPUT"

$PCLI open "https://betterme-pilates.com/en/first-page-brand-palette"
$PCLI resize 402 874
sleep 2

# Step 1 — snapshot FIRST to check for banners
$PCLI snapshot
# → See cookie banner with "Accept All" [ref=e5] — dismiss it BEFORE screenshotting
$PCLI click e5
sleep 1

# Re-snapshot after dismissing banner
$PCLI snapshot
# → Clean page: heading "Choose your goal", options [e12, e13, e14], CTA "Continue" [e20]

# NOW screenshot the clean page (no cookie banner)
$PCLI screenshot --full-page --filename="$OUTPUT/step_001.png"

# Take action
$PCLI click e12
sleep 0.5
$PCLI click e20
sleep 1

# Step 2 — snapshot first, no banner → screenshot immediately
$PCLI snapshot
# → Informational page, CTA "Next" [e25]
$PCLI screenshot --full-page --filename="$OUTPUT/step_002.png"
$PCLI click e25
sleep 1

# ... continue until funnel end or max steps ...

$PCLI close
```
