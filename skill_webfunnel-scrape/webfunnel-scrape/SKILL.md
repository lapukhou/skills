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

#### a. Snapshot the page
```bash
$PCLI snapshot
```

Read the snapshot output carefully. It contains the accessibility tree with element refs.

On the **very first step**, add `sleep 1` before the snapshot to let the page render initially. On all subsequent steps the snapshot happens right after step (f), so no additional sleep is needed — the page has already been given time to update.

#### b. Check for loader/progress screens

Loading screens, progress indicators, and animated transitions are **real funnel steps** — they're intentional UX design (e.g., "Calculating your IQ score..." with a progress bar, or checkmarks appearing one by one). They must be captured, not skipped.

**How to detect loaders in the snapshot:**
- Progress bars (`progressbar`, `meter`, percentage text like "69%")
- Spinner/loading text ("Loading...", "Calculating...", "Analyzing...", "Please wait", "Processing...")
- Animated checklists (items appearing with checkmarks one by one)
- Any content that suggests a timed transition with no user action required (no CTA buttons, no quiz options — just a progress animation)

**If a loader is detected:**

1. **Screenshot the loader immediately** — viewport-only, no `--full-page` (viewport-only is faster and avoids the loader disappearing during the slow full-page scroll+stitch):
   ```bash
   $PCLI screenshot --filename=<output_dir>/step_<NNN>_loader.png
   ```

2. **Poll until the loader finishes** — snapshot every 2–3 seconds, up to 30s total, until the page content changes (different heading, no more progress bar, new structure):
   ```bash
   sleep 3
   $PCLI snapshot
   # still loading? wait more:
   sleep 3
   $PCLI snapshot
   # repeat until content changes or 30s elapsed
   ```

3. **The post-loader page is the new current step** — go to step (c) with the new snapshot and continue the normal flow (dismiss banners → screenshot → identify action → etc.)

#### c. Dismiss cookie/consent banners

**Never screenshot a page with a cookie/consent banner visible.** Check the snapshot for banners first and dismiss them before capturing.

Look for these patterns in the snapshot:
- `dialog "Privacy"`, `region "Cookie banner"`, or similar cookie/consent containers
- Buttons like "Accept All Cookies", "Accept All", "Accept", "Got it", "OK", "Agree", "Reject All"
- Any overlay/modal related to cookies, privacy, or consent

If a banner is found:
```bash
$PCLI click <accept_button_ref>
sleep 1
$PCLI snapshot
```

Only proceed to screenshot after the banner is dismissed and the page is clean.

#### d. Capture full-page screenshot
```bash
$PCLI screenshot --full-page --filename=<output_dir>/step_<NNN>.png
```

Use zero-padded step numbers: `step_001.png`, `step_002.png`, etc.

#### e. Identify and execute the action

Analyze the snapshot to determine the page type and take the appropriate action:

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

```bash
# Click a quiz option
$PCLI click <option_ref>
sleep 0.5
# Click the CTA button (if exists)
$PCLI click <cta_ref>
```

#### f. Immediate post-action capture (screenshot-first approach)

This step is **critical** and must not be skipped. The key insight from testing: if you snapshot first and then screenshot, fast loaders will disappear before the screenshot command executes. You must **screenshot first, analyze second**.

```bash
sleep 0.5
# 1. Screenshot FIRST (captures whatever is on screen — maybe a loader, maybe the next page)
$PCLI screenshot --filename=<output_dir>/step_<NNN>_post_action.png
# 2. THEN snapshot to analyze what we captured
$PCLI snapshot
```

Now read the snapshot:
- **If it shows a loader/progress screen**: great — you already have a screenshot of it from step 1! Rename or keep the file as `step_<NNN>_loader.png`. Now poll until the loader finishes (sleep 3, snapshot, repeat up to 30s), then screenshot the result as the next step.
- **If it shows a normal page (quiz, CTA, etc.)**: the post-action screenshot is just a duplicate of what the next step's full-page screenshot will capture. You can delete it or ignore it. Continue the normal flow.
- **If it shows the same page as before** (action didn't navigate): this can happen when a click selects an option without navigating. In this case, the page content hasn't changed and you can continue with the next step.

Why 0.5s? Because loaders need a moment to appear after a click. But any longer and fast loaders may complete before your screenshot. This is the sweet spot between "page hasn't rendered yet" and "loader already finished."

Once you have a stable (non-loader) snapshot, go back to step (a) for the next iteration. The snapshot you just took IS the snapshot for step (a) — no need to take another one or add a sleep.

#### g. Stall detection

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
- **Loading states**: Loaders and progress screens are real funnel steps — screenshot them first, then wait for completion and screenshot the result (see step 4c above)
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

# Step 1 — (a) snapshot (first step, so we added a sleep above)
$PCLI snapshot
# → (b) no loader
# → (c) cookie banner with "Accept All" [ref=e5] — dismiss it
$PCLI click e5
sleep 1
$PCLI snapshot
# → (d) clean page now — screenshot
$PCLI screenshot --full-page --filename="$OUTPUT/step_001.png"
# → (e) quiz options [e12, e13, e14], CTA "Continue" [e20] — click
$PCLI click e12
sleep 0.5
$PCLI click e20
# → (f) screenshot-first post-action capture
sleep 0.5
$PCLI screenshot --filename="$OUTPUT/step_002_post_action.png"
$PCLI snapshot
# → snapshot shows normal quiz page (no loader) — delete the extra screenshot, continue
rm "$OUTPUT/step_002_post_action.png"
# This snapshot becomes step 2's snapshot

# Step 2 — snapshot from (f) above, no loader, no banner
$PCLI screenshot --full-page --filename="$OUTPUT/step_002.png"
# → (e) CTA "Next" [e25]
$PCLI click e25
# → (f) screenshot-first post-action capture!
sleep 0.5
$PCLI screenshot --filename="$OUTPUT/step_003_loader.png"
$PCLI snapshot
# → snapshot shows "Calculating..." at 37% — LOADER DETECTED!
# → we already have the screenshot from the line above — loader captured!
# → now poll until it finishes
sleep 3
$PCLI snapshot
# → still loading (75%)...
sleep 3
$PCLI snapshot
# → done! new page content — this becomes step 4's snapshot
$PCLI screenshot --full-page --filename="$OUTPUT/step_004.png"

# ... continue until funnel end or max steps ...

$PCLI close
```
