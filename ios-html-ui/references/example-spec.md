---
title: "The Oath — iOS MVP PRD"
source_concept: "./concept.md"
platform: iOS
tags: [prd, ios, mvp]
---

# The Oath — iOS MVP PRD

## Overview

- **Concept**: A wake-up alarm that cannot be silenced except by completing a pre-committed, sensor-verified physical mission.
- **Core job**: Begin the day's intended activities at a planned wake time.
- **Primary user**: Chronic snoozer who has tried standard alarm apps and still dismisses or oversleeps.
- **MVP thesis**: At ship, no user can silence the alarm while horizontal, and every morning ends either in a verified physical action or a logged failure.

## Scope

### Feature List

| ID | Feature | Purpose (≤ 10 words) | Trigger | Behavior | Depends on |
|----|---------|----------------------|---------|----------|------------|
| F1 | Locked-Until-Verified Alarm | Block dismissal until mission is completed | Alarm fire time reached | Full-screen takeover; no dismiss surface; only mission CTA silences audio | Notification permission, Critical Alerts entitlement |
| F2 | Reliability Layer | Fire through Silent and DND | Alarm armed | Uses iOS Critical Alerts + background audio + full-volume override; nightly self-test on arming | Critical Alerts entitlement, background audio mode, notification permission |
| F3 | Anti-Tamper Stake | Prevent half-asleep sabotage of the alarm | Oath sealed | Alarm settings, mission, and volume locked until next wake; optional Screen Time config profile blocks uninstall overnight | Screen Time (optional configuration profile) |
| F4 | Photo-of-Target Mission | Verify user reached a physical location | Alarm firing, photo mission selected | Camera opens; on-device CV confirms object match, perspective, and anti-replay (no screen-of-screen, no saved photo) | Camera permission, on-device vision model |
| F5 | Motion-Signature Mission | Verify physical motion sequence | Alarm firing, motion mission selected | Accelerometer confirms committed motion (N steps, stair climb, or defined pattern); re-verifies if phone goes horizontal | Motion & Fitness permission |
| F6 | Post-Wake Monitoring Window | Prevent crawl-back-to-bed after verification | Verification succeeds | 10–15 min passive watch; if phone flat + stationary + ambient light low + device pose horizontal → alarm re-fires with new mission | Motion permission, ambient light sensor |
| F7 | Night-Before Intent Capture | Bind evening-rational-self to morning action | Arm-alarm flow | User commits tomorrow's first action and writes one-sentence "why"; both replayed on successful wake | none |
| F8 | Obstacle Removal Protocol | Surface pre-bed micro-commitments | Arm-alarm flow | 3-item toggle checklist (e.g., clothes laid out, water filled, phone docked); non-enforced | none |
| F9 | Single-Decision Wake Flow | Eliminate morning decision load | Alarm firing | Overlay shows only mission; no snooze, no settings, no alternate path | F1 |
| F10 | Intention Journal | Persist the evening "why" across mornings | Nightly intent capture saved | Entry appended to timeline; replayed on Verified Wake screen | F7 |
| F11 | Forgiving Streak System | Protect identity from single-miss wipeout | Wake result recorded | Rolling 7-day completion rate; three consecutive successes restore a missed day | F4 or F5 result |
| F12 | Post-Wake Completion Screen | Mark the finish line | Verification succeeds | Full-screen moment: stamped day, intention replay, reclaimed-time counter, identity line | F7, F11 |
| F13 | Identity Timeline | Surface pattern and progress over time | User opens app post-wake | Scrollable month view of stamped mornings with inline intention and mission; pattern callouts | F10, F11 |
| F14 | Bedtime Reminder | Light nudge toward earlier arming | Configured reminder time | Local notification; non-enforcing; single tap enters Arm flow | Notification permission |
| F15 | Target Library | Store reusable verification targets | User adds/edits target | 5–10 registered real-world objects in the user's space; each with label and reference photo(s) | Camera permission, on-device vision model |
| F16 | Nightly Self-Test | Catch device misconfiguration before sleep | Arm flow reaches readiness panel | Checks DND posture, ringer volume, battery, notification permissions, Critical Alerts grant; surfaces concrete warnings | Notification settings API |

### Content Model

| Content | Fields (conceptual) | Lifetime | Where shown |
|---------|---------------------|----------|-------------|
| Oath | wake time, mission type, mission target ref, intention text, obstacle-checklist state, sealed-at timestamp | Until next wake result recorded | Arm flow, Oath Sealed, Alarm Overlay |
| Target | label, reference photo(s), feature signature, category | Until user deletes | Target Library, Arm flow mission picker, Mission Capture |
| Wake Result | oath ref, fire time, verification method, verified-at, monitoring-window outcome (held/re-fired), reclaimed-time delta | Rolling 90 days | Verified Wake, Identity Timeline, Weekly Pattern |
| Intention | text, authored-at, oath ref | Rolling 90 days | Verified Wake replay, Identity Timeline entries |
| Streak State | rolling 7-day completion rate, consecutive-success counter, restore-credit pool | Ongoing | Verified Wake, Identity Timeline header |

### Out-of-Scope Mechanics (functional)

- No faster alarm setup or custom ringtone library.
- No math puzzles or mental tasks as dismissal gates. Missions must require verticality.
- No social features, accountability pairing, shared streaks, or public profiles.
- No sleep tracking, sleep-cycle wake timing, or bed-sensor integration.
- No consecutive-day streak counter that wipes on single failure.
- No shame copy, public failure states, or loss-framed notifications.
- No soft dismiss, no "just this once" escape, no volume-down silence.

## Structure

### Information Architecture

```
Root
├─ Home                              (tab-less root; shows Identity Timeline + arm CTA)
│  ├─ Arm the Oath                   (pushed, multi-step)
│  │  ├─ Mission Picker              (pushed)
│  │  ├─ Target Library              (pushed from Mission Picker or Home settings)
│  │  │  └─ Target Registration      (pushed)
│  │  ├─ Intention Entry             (pushed)
│  │  ├─ Obstacle Checklist          (pushed)
│  │  └─ Readiness Panel             (pushed)
│  ├─ Identity Timeline              (Home content; tap a day → Day Detail)
│  │  ├─ Day Detail                  (pushed)
│  │  └─ Weekly Pattern              (pushed from Timeline header)
│  └─ Settings                       (pushed from Home top-right)
│     ├─ Target Library              (pushed — same view as arm-flow sub-route)
│     ├─ Bedtime Reminder            (pushed)
│     ├─ Default Mission Rotation    (pushed)
│     └─ Uninstall Protection        (pushed — Screen Time profile enrollment)
├─ Oath Sealed                       (full-screen cover, from Arm completion)
└─ Alarm Overlay                     (full-screen cover, system-invoked at fire time)
   └─ Mission Capture                (full-screen cover, from Alarm Overlay)
      └─ Verified Wake               (full-screen cover, from verification success)
```

- **Entry points**:
  - Scheduled local bedtime reminder → Home with Arm CTA pulsing.
  - Alarm fire time → system triggers Alarm Overlay regardless of app state.
  - Cold launch → Home; if an Oath is currently sealed, Home shows the sealed-state banner with read-only view.
- **Dead ends**:
  - Alarm Overlay: only forward path is Mission Capture. No back, no home.
  - Verified Wake: forward path is "Start the day" (exits to Home) or auto-dismiss to Home after 30s idle.
- **Deep links**:
  - Bedtime Reminder notification → Arm the Oath (step 1).
  - Self-test warning notification (e.g., DND misconfigured) → Readiness Panel.

### Core Flows

#### Flow A: Arm the Oath (night)
Precondition: User is on Home before bedtime. No Oath currently sealed.
Actors: user, system.
1. User taps Arm the Oath → system pushes Arm flow step 1 (wake time).
2. User sets wake time → system pushes Mission Picker.
3. User selects a mission type (photo or motion) and a specific target → system validates target readiness.
   - 3a (photo, target library empty): system routes to Target Library → Target Registration; on save, returns to Mission Picker.
4. User writes one-line intention → system persists to Oath draft.
5. User toggles Obstacle Checklist items (3 items, optional) → system persists states.
6. System displays Readiness Panel with self-test results.
   - 6a (any self-test warning): user must acknowledge each warning before "Seal the Oath" enables.
7. User taps Seal the Oath → system locks all Oath settings, schedules alarm, presents Oath Sealed (full-screen cover).
8. User taps to dismiss → system returns to device lock screen.
N. Terminal: Oath sealed, alarm armed, settings locked until next wake result.

#### Flow B: Alarm Fire and Mission (morning) — Core Loop
Precondition: Oath sealed. Alarm fire time reached. Device may be locked, silent, or in DND.
Actors: user, system.
1. System fires Critical Alert → Alarm Overlay presents as full-screen cover over lock screen or any foreground app.
2. System plays audio at override volume + continuous haptic.
3. User sees only: target photo (or motion instruction), camera/motion CTA, no dismiss.
4. User taps the CTA → system presents Mission Capture.
   - 4a (photo mission): camera opens with live CV overlay showing target outline + confidence meter.
   - 4b (motion mission): instruction card + live sensor progress (e.g., step counter).
5. User performs the action.
   - 5a (photo match confirmed): proceeds to step 6.
   - 5b (motion signature confirmed): proceeds to step 6.
   - 5c (3 consecutive photo-match failures): system offers motion fallback → retry on new path.
   - 5d (phone returns horizontal during motion): system resets progress; user must resume vertical.
6. System silences audio and haptic, records Wake Result (verification method, timestamp) → presents Verified Wake.
7. System starts Post-Wake Monitoring Window (10–15 min, passive).
   - 7a (phone goes flat + stationary + low ambient light + horizontal pose for ≥ 90s): system re-fires alarm with new mission → return to step 1 (new challenge).
   - 7b (window elapses without re-fire): system closes Oath, updates streak.
8. User taps "Start the day" (or is auto-returned to Home after 30s) → Identity Timeline reflects today's stamped morning.
N. Terminal: Oath closed, Wake Result recorded, streak updated.

#### Flow C: Target Registration
Precondition: User is in Target Library. Camera permission granted (if not, system requests inline).
Actors: user, system.
1. User taps Add Target → system presents camera view with capture guidance.
2. User captures a reference photo of a real object in their space → system runs on-device feature-quality check.
   - 2a (insufficient features / low light): system shows "Retake" with one-line reason; capture repeats.
3. User enters short label (e.g., "coffee machine") → system saves target to library.
4. System prompts for optional second angle to strengthen signature.
5. User returns to Target Library → new target appears with label and reference thumbnail.
N. Terminal: Target persisted, available in Mission Picker.

#### Flow D: Nightly Self-Test Failure Recovery
Precondition: User is in Readiness Panel during Arm flow. Self-test reports one or more warnings.
Actors: user, system.
1. System lists each warning as an actionable row (e.g., "DND is on — The Oath may be silenced. Tap to fix.").
2. User taps a row → system deep-links to the relevant iOS Settings page via standard URL scheme.
3. User changes the setting → returns to the app.
4. System re-runs the specific check on foreground → row transitions to pass (checkmark) or retains the warning.
5. User repeats for each warning until all pass or the user explicitly acknowledges an unresolved warning ("Seal anyway").
6. User taps Seal the Oath → Flow A step 7.
N. Terminal: Oath sealed (with acknowledged warnings flagged on tomorrow's Wake Result).

#### Flow E: Permission Denial Recovery (steady state)
Precondition: User opens app. One or more required permissions (Notifications, Critical Alerts, Camera, Motion) are missing or downgraded since last session.
Actors: user, system.
1. System detects the missing permission on app foreground.
2. Home banner replaces the Arm CTA with a single actionable row: "The Oath needs [permission] to fire through Silent/DND. Tap to grant."
3. User taps → system opens the native permission prompt (first time) or deep-links to Settings (subsequent).
4. User grants → returns to app → banner clears → Arm CTA returns.
N. Terminal: Permissions restored, user may proceed to Flow A.

### Interaction Rules

- Arming an Oath requires an explicit terminal tap on "Seal the Oath." No auto-seal on back-press.
- All cancellations and edits inside the Arm flow are standard taps; once sealed, no in-product edit path exists until next wake.
- Alarm Overlay has no swipe-down, no home-indicator dismissal, no Control Center access path while presenting (uses `fullScreenCover` and suppresses standard system gestures where platform permits).
- Volume-down press during Alarm Overlay produces no audible volume change (Critical Alerts override) and no visual feedback.
- Mission Capture camera opens directly on CTA tap — no intermediate confirmation.
- Photo-match confidence threshold is system-owned. Users do not see raw percentages; the meter presents only "Getting closer" and "Matched."
- After 3 failed photo matches in a single mission, system offers motion fallback. This fallback is offered once per Oath, not re-offered if the user chooses to keep retrying photo.
- Haptic on Alarm Overlay is continuous until verification; haptic on Verified Wake is a single `.success` notification.
- Reduce Motion disables desaturation and fade transitions but never the mission gate itself.
- All iOS system sounds respect Focus modes *except* the alarm — Critical Alerts override.
- The Screen Time uninstall-protection profile is opt-in and explained before enrollment. Its removal requires the user's device passcode.
- Copy throughout the product is second-person present-tense ("You show up today"). No second-person shame ("You let yourself down"). No first-person product voice.

### State Logic

**Oath lifecycle**

| From | Event | To | Side effect |
|------|-------|-----|-------------|
| Unarmed | User completes Arm flow | Sealed | Alarm scheduled; settings locked; Oath Sealed presented |
| Sealed | Alarm fire time reached | Firing | Alarm Overlay presented; audio + haptic active |
| Firing | Mission verification succeeds | Verified | Audio silenced; Verified Wake presented; monitoring window starts |
| Verified | Monitoring window detects return-to-bed | Firing (re-challenge) | New mission selected; audio + haptic resume |
| Verified | Monitoring window elapses | Closed | Streak updated; Oath archived to Identity Timeline |
| Firing | User force-restarts device | Firing | Alarm resumes on next boot (persistent foreground service) |
| Sealed | User attempts uninstall (profile enrolled) | Sealed | Uninstall blocked; system toast noted |

**Mission verification (photo)**

| From | Event | To | Side effect |
|------|-------|-----|-------------|
| Framing | Low confidence | Framing | "Getting closer" hint |
| Framing | High confidence + anti-replay pass | Matched | Success haptic; proceed to Verified Wake |
| Framing | Anti-replay flag (screen-of-screen or static image) | Framing | Silent fail; retry counter increments |
| Framing | 3 consecutive retries | Fallback Offered | Motion fallback card presented |
| Fallback Offered | User accepts | Motion mission active | Switch to motion path |
| Fallback Offered | User declines | Framing | Retry counter resets once; no further fallback offered this Oath |

## Skeleton

### View Inventory

| ID | View | Entry point | Primary job | Dismissal |
|----|------|-------------|-------------|-----------|
| V1 | Home | App launch | Show streak + timeline preview + Arm CTA | Push or cover transitions only |
| V2 | Arm the Oath | Home → Arm CTA | Stepwise construction of tonight's Oath | Back, or Seal → V3 |
| V3 | Oath Sealed | V2 → Seal | Emotional anchor; confirm lock | Tap to return to lock screen |
| V4 | Alarm Overlay | System-invoked at fire time | Present the only path to silence | Mission CTA → V5 only |
| V5 | Mission Capture | V4 → CTA | Execute and verify the mission | Verified → V6; back not available |
| V6 | Verified Wake | V5 verified | Close the day's Oath with replayed intention | "Start the day" → V1, or auto-dismiss 30s |
| V7 | Identity Timeline | V1 scroll, or V6 → "Start the day" | Show stamped mornings + patterns | Back |
| V8 | Day Detail | V7 tap a day | Show one morning's intention, mission, outcome | Back |
| V9 | Weekly Pattern | V7 header tap | Show 7-day trend and callouts | Back |
| V10 | Target Library | V1 → Settings, or V2 → Mission Picker | Add / edit / delete verification targets | Back |
| V11 | Target Registration | V10 → Add Target | Capture and label a new target | Save → V10; cancel → V10 |
| V12 | Settings | V1 top-right | Configure reminder, default mission, uninstall protection | Back |
| V13 | Readiness Panel | Final step of V2 | Surface and resolve self-test warnings | Seal → V3 |

### Per-View Spec

#### V1: Home
**Purpose**: Show current streak, recent timeline, and the primary Arm CTA. The only persistent product surface outside the alarm.
**Entry**: App launch, return from V6, or back from any pushed view.
**Components** (top → bottom):
- Header: identity line ("Day 42 of showing up for mornings") with streak indicator (rolling 7-day ring).
- Timeline Preview: last 7 days as stamped thumbnails; tapping any thumbnail pushes V8.
- Arm CTA: large button labeled "Arm tonight's Oath" or — if already sealed — a read-only Sealed State Card.
- Footer gear icon: pushes V12 Settings.
**States**:
- Default (pre-bedtime, unarmed): CTA enabled.
- Sealed: CTA replaced with Sealed State Card showing wake time, tonight's target label, and a lock glyph. No edit surface.
- Post-wake (same day, < 12h since Verified Wake): header shows reclaimed-time delta; CTA re-appears at bedtime reminder or next evening.
- Permission-missing: CTA replaced with a red-bordered Permission Banner per Flow E; tapping opens native prompt or iOS Settings.
- Empty (first session after Target Registration): timeline shows onboarded placeholder; CTA enabled.
- Error (data read failure): timeline shows single retry row; CTA remains available.
**Interactions**:
- Tap CTA → push V2.
- Tap gear → push V12.
- Tap any timeline thumbnail → push V8.
- Long-press header → push V9.
**Navigation**:
- In: app launch, back from pushed, V6 exit.
- Out: V2 (Arm), V8 (Day Detail), V9 (Weekly Pattern), V12 (Settings).
**Information design**: streak identity line is the visual anchor. Timeline thumbnails read as a calendar band. Arm CTA is the only high-contrast element below the fold.

#### V2: Arm the Oath
**Purpose**: Walk the user through committing to tomorrow's wake time, mission, intention, and obstacles.
**Entry**: V1 Arm CTA, or bedtime-reminder deep link.
**Components** (top → bottom, across steps):
- Step indicator (1 of 5 → 5 of 5) in the nav bar.
- Step 1 — Wake Time: standard iOS time picker.
- Step 2 — Mission Picker: segmented control (Photo / Motion); target card showing tonight's choice with "Change" row pushing V10; for Motion, a second card selecting pattern (e.g., "20 steps," "climb stairs").
- Step 3 — Intention Entry: single-line text field, placeholder "Why does tomorrow morning matter?", 140-char cap.
- Step 4 — Obstacle Checklist: 3 toggle rows. User can edit default items in V12.
- Step 5 — Readiness Panel: see V13.
- Footer: Continue button; on final step, becomes Seal the Oath.
**States**:
- Default: current step rendered.
- Step 2 with empty Target Library (photo mission): inline prompt "Register your first target" that pushes V10 → V11.
- Step 5 with warnings: Seal button disabled until each warning is acknowledged or resolved.
- Error (schedule alarm failure at Seal): inline error with retry; Oath not sealed.
**Interactions**:
- Continue → next step.
- Back (nav bar) → previous step (state preserved).
- Seal the Oath (final) → seal Oath, present V3 as `fullScreenCover`.
**Navigation**:
- In: from V1.
- Out: V3 on Seal; V1 on back from step 1; V10 via Mission Picker change.
**Information design**: one focus per step. No step cross-references. Readiness Panel is visually distinct from prior steps to signal the gate.

#### V3: Oath Sealed
**Purpose**: Emotional anchor at the moment of commitment. Confirm what is now locked.
**Entry**: V2 Seal.
**Components** (z-order, top → bottom):
- Dark full-screen background.
- Single headline: "Your Oath is sealed."
- Context line: "Wake at [HH:mm]. Tonight's target: [target label]."
- Discreet sub-line: intention text, italicized, one line.
- Small lock glyph with caption "Settings locked until morning."
- Dismissal affordance: full-screen tap-to-dismiss.
**States**:
- Default.
- Reduce Transparency / Reduce Motion: background is flat; no fade in.
**Interactions**:
- Tap anywhere → dismiss to lock screen (app backgrounds).
**Navigation**:
- In: V2 Seal.
- Out: device lock screen / home screen.
**Information design**: headline is primary; everything else is supporting. No CTAs. Quiet.

#### V4: Alarm Overlay
**Purpose**: Present the only path to silence the alarm. Deny every other path.
**Entry**: System-invoked at the sealed wake time.
**Components** (z-order):
- Full-screen cover, high-contrast (light background, dark text) for morning legibility.
- Mission target photo (or motion instruction diagram) occupying upper 60%.
- Mission label: "Photograph the [target label]" or "Walk [N] steps."
- Single CTA button: camera icon (photo) or footstep icon (motion).
- Intentionally absent: snooze, dismiss, settings gear, clock, notification-shade pull.
- Continuous haptic + audio (managed by F2, not a visible component).
**States**:
- Default (firing).
- Re-firing (after monitoring detected return-to-bed): same layout, copy prefix "Again — " added to mission label; new target if rotation applies.
- Reduce Motion: no pulse on CTA; button remains static with visible affordance.
- Accessibility (VoiceOver): CTA reads "Start mission. This is the only way to silence the alarm."
**Interactions**:
- Tap CTA → present V5.
- Any other tap → no-op.
- Volume-down hardware press → no-op (audible).
- Power button → screen off but audio + haptic persist; wake → overlay remains.
**Navigation**:
- In: system alarm fire.
- Out: V5 only.
**Information design**: target image is dominant; CTA is the only interactive element. Copy is ≤ 6 words visible at once.

#### V5: Mission Capture
**Purpose**: Run the photo or motion verification with live feedback.
**Entry**: V4 CTA.
**Components** (photo mission):
- Live camera preview full-screen.
- Target outline overlay (ghosted reference shape) centered.
- Confidence meter: thin top strip with "Getting closer" → "Matched" states.
- Retry counter text, small, top-right ("Attempt 2 of 3").
- Fallback card (presented after 3 failures): "Motion fallback available — [Accept] [Keep trying]."
**Components** (motion mission):
- Instruction headline ("Walk 20 steps — keep the phone upright").
- Live progress ring (steps counted, motion quality).
- Warning banner if phone is horizontal for > 3s: "Hold the phone upright."
**States**:
- Framing (photo): meter below match threshold.
- Matched (photo): meter full, success haptic, auto-advance to V6 after 300ms.
- Fallback Offered: card visible over camera preview.
- Active (motion): ring incrementing.
- Invalidated (motion): progress resets; banner visible.
- Permission-denied (camera or motion): system prompt presented inline; if denied, V5 shows a directional card pointing to Settings — alarm remains firing until user re-enters via re-prompt or motion fallback (if applicable).
- Error (camera hardware fault): card with motion fallback prefilled; alarm remains firing.
**Interactions**:
- Shutter tap (photo): capture frame; evaluated server-less on-device.
- Fallback Accept → switch to motion mission mid-flow.
- Keep trying → dismiss card; continue framing.
- No back. No cancel.
**Navigation**:
- In: V4.
- Out: V6 on success.
**Information design**: confidence signal is primary. Retry counter is secondary. Text copy minimized; visual target matching dominates.

#### V6: Verified Wake
**Purpose**: Mark the finish line; replay the intention; close the Oath.
**Entry**: V5 verification success.
**Components** (top → bottom):
- Full-screen calm-bright background.
- Stamped day on a 30-day timeline band.
- Intention replay, rendered in the user's words in quotation typography.
- Reclaimed-time counter: "+[N] minutes vs. your snooze average."
- Identity line: "Day [N] of being someone who shows up for mornings."
- Monitoring-window strip at bottom: "We'll keep watching for [12] minutes."
- Primary button: "Start the day" → V1.
**States**:
- Default.
- First verified wake ever (N=1): identity line reads "Day 1 — the first of a streak." No reclaimed-time delta shown.
- Re-challenge imminent (returning here after 7a re-fire logic): banner above button reads "New challenge issued."
- Reduce Motion: timeline stamp animation skipped; renders in final state.
**Interactions**:
- Tap "Start the day" → V1.
- Auto-dismiss to V1 after 30s of no interaction.
- Swipe down → no-op (intentional; this is a completion moment, not a modal).
**Navigation**:
- In: V5.
- Out: V1.
**Information design**: single most polished surface in the product. Timeline stamp and identity line compete for first read; stamp wins on first-time, identity wins thereafter.

#### V7: Identity Timeline
**Purpose**: Show the stamped-morning history with pattern callouts.
**Entry**: V1 scroll, V6 exit, or header tap on V1.
**Components** (top → bottom):
- Header with current rolling-7-day rate and streak indicator.
- Pattern callouts: 1–3 insight cards (e.g., "Nights when Oath was armed before 11pm succeeded 84% of the time").
- Month-view grid or vertical scroll of stamped days.
- Each day cell: date, mission glyph, intention preview, verification outcome.
**States**:
- Default.
- Empty (fewer than 3 days of data): pattern callouts hidden; grid shows only populated days.
- Error (data fetch failure): retry row at top of list; pre-cached days still visible.
**Interactions**:
- Tap a day cell → push V8.
- Tap header streak → push V9.
- Pull-to-refresh → recompute patterns.
**Navigation**:
- In: V1, V6.
- Out: V8, V9, back to V1.
**Information design**: callouts above the grid. Grid is scannable; no deep color coding — monochrome with a single accent for successful days.

#### V8: Day Detail
**Purpose**: Show one morning's Oath and outcome in full.
**Entry**: V7 day cell tap.
**Components**:
- Date header.
- Mission summary: type, target label, reference thumbnail.
- Intention text, full.
- Verification summary: method, verified-at, any re-fires triggered by monitoring window.
- Reclaimed-time delta for that day.
- Obstacle checklist state (which items were toggled that night).
**States**:
- Default.
- Failed wake (if applicable in MVP — alarm eventually timed out or battery died mid-fire): summary explicitly states the failure mode; no shame framing.
**Interactions**:
- None beyond back.
**Navigation**:
- In: V7.
- Out: back to V7.
**Information design**: read-only, factual. Intention is the emotional anchor.

#### V9: Weekly Pattern
**Purpose**: Present 7-day trend with actionable callouts.
**Entry**: V7 header tap.
**Components**:
- 7-day bar or dot plot of verified wakes.
- Top-3 pattern callouts (arm time, mission type success rate, bedtime correlation).
**States**:
- Default.
- Insufficient data (< 7 stamped days): callouts hidden; placeholder "Come back after 7 mornings."
**Interactions**:
- None beyond back.
**Navigation**:
- In: V7.
- Out: V7.
**Information design**: chart is secondary to the callouts; callouts are the user-facing takeaway.

#### V10: Target Library
**Purpose**: Manage the reusable target set used by photo missions.
**Entry**: V1 → Settings → Target Library, or V2 Mission Picker → Change.
**Components**:
- Grid or list of registered targets, each with label and reference thumbnail.
- Add Target row (persistent).
- Per-row actions (swipe or long-press): Rename, Delete, Replace photo.
**States**:
- Default.
- Empty: large inline card "Register your first target" → pushes V11.
- Below minimum (fewer than 3 targets and mission type is photo): warning banner "Add at least 3 targets for nightly rotation."
**Interactions**:
- Tap Add → push V11.
- Tap a target → push V11 in edit mode.
- Swipe-left → Delete (confirm dialog).
**Navigation**:
- In: V12 or V2.
- Out: V11, back.
**Information design**: grid shows visuals first; labels secondary. No counts or stats here — this is a utility library.

#### V11: Target Registration
**Purpose**: Capture and label a single target.
**Entry**: V10 Add Target, or edit tap on a target row.
**Components**:
- Camera preview with guide rectangle.
- Capture button.
- Label field (text, 24-char cap).
- Optional "Add a second angle" row after first capture.
- Quality indicator ("Good features detected" / "Retake — not enough detail").
**States**:
- Default (capture mode).
- Reviewing (post-capture): preview frozen; label field focused.
- Rejected (low feature count): inline reason + Retake button.
- Edit mode: existing photo shown; Replace photo + Rename actions.
**Interactions**:
- Capture → freeze frame, run quality check.
- Retake → return to capture mode.
- Save → persist target, return to V10.
**Navigation**:
- In: V10.
- Out: V10 on save or cancel.
**Information design**: camera preview is dominant; label field becomes dominant only after capture.

#### V12: Settings
**Purpose**: Configure reminder, default mission rotation, uninstall protection, and default obstacle list.
**Entry**: V1 gear icon.
**Components** (list rows):
- Bedtime Reminder: time picker + on/off toggle.
- Default Mission Rotation: rule selector ("Rotate photo targets," "Motion only," "User-chosen nightly").
- Default Obstacle Checklist: edit 3 items used in V2 step 4.
- Uninstall Protection: status row; tap → enrollment explainer + Screen Time configuration profile flow.
- Target Library: pushes V10.
- Permissions: read-only summary of granted permissions; each tappable to iOS Settings.
**States**:
- Default.
- Uninstall Protection enrolled: row shows "Enrolled (disable requires device passcode)."
- Uninstall Protection not enrolled: row shows "Not enrolled — alarm cannot block uninstall."
**Interactions**:
- Row taps → per-setting editor or deep link.
**Navigation**:
- In: V1.
- Out: V10, iOS Settings (external), back.
**Information design**: standard iOS grouped list. No marketing copy.

#### V13: Readiness Panel
**Purpose**: Surface and resolve pre-sleep device-configuration risks.
**Entry**: V2 final step.
**Components**:
- Status header with counts: "4 of 5 ready."
- Row per check (DND posture, ringer volume, battery level, notification permission, Critical Alerts grant).
- Each row: name, current value, status (pass / warning / fail), tap-to-fix action.
- Footer: Seal the Oath (primary) — disabled while any fail row remains unacknowledged; Acknowledge Anyway (secondary) when warnings exist.
**States**:
- All pass: Seal enabled; no warnings visible.
- Warnings present: Seal disabled; each warning is tappable to iOS Settings deep link.
- Re-evaluating (after user returns from Settings): row shows spinner briefly, then resolves.
- Persistent fail (e.g., Critical Alerts not granted): Acknowledge Anyway flags the Oath — on tomorrow's Wake Result, system logs "armed with unresolved warning."
**Interactions**:
- Tap warning row → deep link to iOS Settings.
- Tap Acknowledge Anyway → warning row gains an acknowledgment badge; Seal enables.
- Tap Seal → flow A step 7.
**Navigation**:
- In: V2.
- Out: V3 on Seal, V2 previous step on back.
**Information design**: status counts at top; each row is compact and scannable. Fail state is visually distinct from warning.

### Navigation Design

- App uses a single-stack model rooted at V1 Home. No tab bar.
- Arm flow (V2) is a `NavigationStack` with a fixed step indicator — pushes within the stack, not modal steps.
- V3 Oath Sealed, V4 Alarm Overlay, V5 Mission Capture, and V6 Verified Wake are all `fullScreenCover` presentations. Each suppresses swipe-down-to-dismiss.
- V4 Alarm Overlay uses a persistent foreground service + `UIApplication` lifecycle hooks to re-present itself if the app is force-quit during firing (where iOS permits).
- Settings (V12) and Target Library (V10) use `NavigationStack` pushes, reusing V10 across two entry points with identical state.
- Deep links from local notifications (bedtime reminder, self-test warning, permission loss) route to specific views via app-scheme URLs parsed at cold launch and warm foreground.

## Surface

### Visual Tone

- Commitment, not punishment. Typography and chrome read as a signed contract.
- Evening surfaces (V1 Sealed state, V2, V3) are dark, calm, minimal. Low contrast, generous whitespace.
- Morning surfaces (V4, V5, V6) are high-contrast and bright. Visual clarity trumps aesthetic restraint at 6:30am.
- Single accent color reserved for the mission target and the Verified Wake identity line.
- No gradients, no drop shadows, no springy motion. Morning motion is linear; evening motion is ease-out only.
- No illustrations or mascots. Reference photos and user-authored text are the emotional surface.

### iOS Platform Conventions

- **Critical Alerts entitlement**: required to fire through Silent Mode and Focus/DND. Absence is blocking — surfaced as a top-priority row in V13.
- **Background Audio + Background Processing**: used to maintain the firing loop if the user force-quits the app before verification.
- **Screen Time / DeviceActivity**: used by the optional Uninstall Protection (configuration profile). Removal requires device passcode.
- **Focus modes**: respected for Bedtime Reminder. Never respected for the alarm fire itself (Critical Alerts override).
- **Dark Mode**: evening surfaces default to dark regardless of system setting. Morning surfaces default to light regardless of system setting. Settings and Identity Timeline follow system.
- **Dynamic Type**: supported on V1, V2, V7, V8, V9, V12, V13. V4 and V6 use fixed display sizes tuned for morning legibility.
- **Haptics**: `.rigid` impact on Seal the Oath tap; continuous pattern on V4; `.success` notification on V5 matched; none on V6.
- **SF Symbols**: used throughout chrome (gear, back, timeline icons). Not used as the mission target glyph — missions display the user's own reference photo.
- **VoiceOver**: V4 announces the mission and that it is the only path to silence. V6 reads the intention aloud.
- **Reduce Motion**: disables desaturation, pulses, and fades; never disables the mission gate.
- **App Intents / Siri**: "What's my Oath tonight?" and "Arm tonight's Oath with [target]" exposed as App Intents; no Intent exists to disarm or dismiss.
- **Standard System Components**: time pickers, share sheets, permission prompts, iOS Settings deep links — no custom equivalents.

### Copy Voice

- Second-person, present-tense, calm. "You show up today." Never imperative-as-scold ("Get up!"), never exclamatory.
- Noun-led where possible: "Tonight's target: coffee machine." "Your Oath is sealed."
- No shame vocabulary: no *failed*, *missed*, *broken*, *you didn't*. A missed morning is logged as "unverified" or shown factually without judgment.
- Contract vocabulary over enforcement vocabulary: *seal*, *commit*, *trust* preferred over *lock*, *force*, *block*. Exception: Anti-Tamper Stake settings surface may read "locked" where factual accuracy matters (V1 Sealed State Card).
- Example strings:
  - V3: "Your Oath is sealed. Tonight you trust tomorrow-you."
  - V4: "Photograph the coffee machine."
  - V6: "Day 42 of being someone who shows up for mornings."
  - V13 warning: "Do Not Disturb is on. The Oath will still fire, but confirm Critical Alerts below."

### Motion & Feedback

- V2 step transitions use a 250ms push; back is 200ms.
- V3 enters with a 600ms fade from black; no easing flourish.
- V4 presents with no animation — instantaneous — regardless of device state at fire time.
- V5 camera preview has no entry animation; target outline fades in over 150ms once camera is ready.
- V5 Matched state plays a 300ms `.success` haptic + a subtle checkmark overlay; auto-advances to V6 on completion.
- V6 stamps the day on the timeline with a 400ms linear animation; intention text crossfades at 200ms.
- Reduce Motion jumps every transition to the end state.
- Alarm audio respects no ramp envelope — full volume from T=0. Haptic pattern is continuous, not crescendoing.

## Out of Scope

- No alarm setup without a mission — every alarm is an Oath.
- No snooze at any interval, under any condition.
- No custom ringtone library. Alarm sound is system-selected for maximum audibility; user cannot reduce below the critical threshold.
- No math puzzles, trivia, typing challenges, or any cognitive task as the dismissal gate. Missions must require verticality.
- No social features: no partner accounts, shared streaks, leaderboards, public identity, or morning broadcasts.
- No sleep tracking, sleep-stage analysis, or bed-sensor integration. Concept defers to Sleep Cycle and Apple Health for these jobs.
- No consecutive-day streak counter; only a rolling 7-day rate plus a restore-credit system (F11).
- No shame copy, loss-framed notifications, or public failure states.
- No daytime alarms or meditation-style sessions. Product runs against a single nightly wake event.
- No Apple Watch companion at MVP.
- No iPad or macOS support at MVP.
- No backup / restore of Target Library across devices at MVP.
- No hard block on device use pre-Oath (the product does not gate app usage; it only gates the alarm).
- No enforcement of Obstacle Checklist items — they are cognitive primes, not contracts.
- No configurable alarm volume ceiling below system-override level (F3 prevents reducing it; user cannot opt out of that clause while sealed).

## Open Questions

- Default mission rotation when user has registered 3+ targets: app-chosen rotation vs. explicit nightly pick — which is the arm-flow default? (design)
- Monitoring-window length: fixed at 12 minutes, or adaptive to the user's historical return-to-bed pattern? (product)
- Photo-match fallback threshold: offer motion fallback after 3 failures universally, or only after 3 failures with low ambient light detected? (design + product)
- Re-challenge mission selection during monitoring-window re-fire: reuse the original target, pick a different target from the library, or force a motion mission? (product)
- Acknowledge-anyway warnings in V13: should the next morning's Verified Wake surface the acknowledged warning explicitly, or only log it to Day Detail? (design)
