# UX Spec Template — Mobile MVP (Garrett Planes)

This file defines the exact structure of the output `UX.md`, sub-section formats with examples, and a mapping from the input concept.md to UX spec destinations.

The spec is **platform-agnostic**: the only platform assumption is "mobile". No OS names, platform APIs, frameworks, icon libraries, named haptic types, or OS version numbers anywhere — those choices are made downstream in `DESIGN.md`. System-level needs are stated as abstract capabilities ("requires system permission to observe usage of user-selected apps"), and system features by their generic names ("do-not-disturb", "system text scaling", "screen reader").

## Top-level skeleton

```
---
title: "[Concept Name] — Mobile MVP UX Spec"
source_concept: "./CONCEPT.md"
source_hashes:
  CONCEPT.md: "[sha256-12 — compute with `shasum -a 256 CONCEPT.md | cut -c1-12`]"
platform: mobile
tags: [ux-spec, mobile, mvp]
---

# [Concept Name] — Mobile MVP UX Spec

## Overview
## Scope
## Structure
## Skeleton
## Surface
## Out of Scope
## Open Questions  (optional — omit if none)
```

Section order is fixed. Do not add headers not in this list. Do not rename `Scope` → `Functional Scope`, etc.

## Overview (2–6 lines, no prose padding)

Bulleted, each line one assertion:

- **Concept**: one-sentence pitch (derived from concept.md Pitch, compressed to ≤ 25 words)
- **Core job**: one phrase (from concept.md frontmatter `core_job` or inferred)
- **Primary user**: one phrase (inferred from concept; if ambiguous, state the assumption)
- **MVP thesis**: one sentence — what must be true at ship for the MVP to matter

No narrative. No positioning. No strategy.

## Scope

Three sub-sections, in order.

### Feature List

A table — one row per mechanic in concept.md `Core Mechanisms`. IDs are stable across the document.

| ID | Feature | Purpose (≤ 10 words) | Trigger | Behavior | Depends on |
|----|---------|----------------------|---------|----------|------------|
| F1 | Friction Glass | Reduce scroll reward post-bedtime | Monitored app foregrounded after target time | Autoplay off at T=0; color desaturates per schedule; swipe delay adds at T+5 | System permission to observe usage of user-selected apps |
| F2 | One-Tap Off-Ramp | Give user a cheap exit | Long-press on screen edge or device shortcut gesture | Feed dims; 3–4 min breath audio; returns to home | Audio playback (no permission); microphone optional |

Behavior cells are declarative specs, not requirements. Depends-on is platform-level preconditions — nothing about server or database.

### Content Model

A table — one row per distinct content type the app stores or displays. No field-level types; conceptual only.

| Content | Fields (conceptual) | Lifetime | Where shown |
|---------|---------------------|----------|-------------|
| Scroll session | app id, start, end, duration past bedtime | 90 days rolling | Morning Replay, Weekly Pattern |
| Off-ramp event | timestamp, completion (boolean) | 90 days rolling | Morning Replay, Weekly Pattern counter |

Do not describe storage mechanism (databases, sync services, file formats). That is technical.

### Out-of-Scope Mechanics (functional)

Bulleted list — items from concept.md "What This Concept Does NOT Do" that are functional. Drop items that are strategic framing (e.g., "deliberately disruptive positioning").

## Structure

Three sub-sections, in order.

### Information Architecture

An indented outline / tree. Every node is a named view (reusing names from the Skeleton view inventory). Call out modality: `(tab-root)`, `(pushed)`, `(modal sheet)`, `(full-screen cover)`, `(overlay)`.

Example:

```
Root (overlay-only product — no tab bar, no persistent chrome)
├─ In-App Overlay                    (overlay, injected into monitored apps)
│  ├─ Drift Meter                    (persistent bar, passive)
│  └─ Off-Ramp                       (full-screen cover, gesture-triggered)
├─ Morning Replay                    (push-notification entry, opens full-screen)
│  └─ Previous Night Detail          (pushed)
└─ Settings                          (pushed from Morning Replay top-right)
   ├─ Monitored Apps                 (pushed)
   ├─ Bedtime Schedule               (pushed)
   └─ Off-Ramp Gesture               (pushed)
```

Also list, below the tree:

- **Entry points**: how users arrive in the app each day (push, overlay trigger, home-screen launch, voice-assistant / system shortcut…)
- **Dead ends**: any view with no forward navigation, and what the user does there
- **Deep links** (if the concept implies them): one line each

### Core Flows

One sub-heading per flow. Include at minimum:
- The concept's Core Loop as one flow
- One flow per Core Mechanism that involves user-initiated action
- Any error / blocked-permission recovery flow that the steady-state product surfaces

Flow format:

```
#### Flow A: [Name]
Precondition: [one line — assumed true before step 1]
Actors: [user, system, or both]
1. [trigger] → [system response]
2. [next step] → [next system response]
3. ...
N. Terminal: [end state — what view the user is on, what state the system is in]

Alt Na (condition): step diverges → [what happens instead]
```

Example:

```
#### Flow A: Post-Bedtime Scroll (Core Loop)
Precondition: Bedtime passed. User has granted the usage-observation permission. Monitored app foregrounded.
Actors: user, system
1. User opens TikTok → system detects monitored-app foreground event
2. System applies Friction Glass T=0 overlay → autoplay off, color desaturates 10%
3. User scrolls → system increments dwell timer; Drift Meter updates in real time
4. At T+5 min, system adds 150ms swipe delay → user feels resistance on each swipe
5a. User long-presses right edge for 600ms → triggers Flow B (Off-Ramp)
5b. User continues scrolling → system escalates friction per schedule (full desaturation at T+15, pause-card at T+45)
6. User backgrounds the app → system records session; Friction Glass persists for next foreground event
N. Terminal: app backgrounded or dismissed; session logged for Morning Replay.
```

### Interaction Rules

Global principles — bulleted. Each applies across the product.

- All destructive / skip actions require long-press ≥ 500ms. No tap-to-skip anywhere.
- Drift Meter is never dismissable within a monitored-app session.
- Haptic feedback on off-ramp trigger: a soft tap at gesture start, a firm pulse at completion.
- The system reduce-motion setting disables the desaturation animation but not the end state.
- All product sounds respect silent mode and do-not-disturb.

Aim for 4–10 bullets. These are the rules a reviewer would ask about in a kickoff.

### State Logic (optional — include only for mechanics with ≥ 3 meaningful states)

A table per stateful mechanic.

| From | Event | To | Side effect |
|------|-------|-----|-------------|
| Pre-bedtime | Clock crosses target time | T=0 (Friction Glass armed) | none visible until monitored app opens |
| T=0 | Monitored app foregrounded | T=0 (overlay active) | autoplay off, 10% desaturation |
| T=0 (overlay active) | 5 min dwell | T+5 | +150ms swipe delay |
| T+5 | 10 min dwell | T+15 | full desaturation |
| T+15 | 30 min dwell | T+45 | pause-card presented |
| Any | Off-Ramp gesture | Off-Ramp view | Friction Glass session ends |
| Any | Bedtime passes next day | Pre-bedtime | all counters reset |

## Skeleton

Three sub-sections.

### View Inventory

A table — one row per view. Keep view names identical to Structure/IA.

| ID | View | Entry point | Primary job | Dismissal |
|----|------|-------------|-------------|-----------|
| V1 | In-App Overlay | Automatic: monitored-app foreground post-bedtime | Make scrolling progressively less rewarding | Monitored app backgrounded |
| V2 | Off-Ramp | Long-press edge, or device shortcut gesture | Give user a 3–4 min guided exit | Timer complete → home; or long-press-skip |
| V3 | Morning Replay | Morning push notification, or app launch before 11am | Show last night's scroll timeline | Swipe down, or tap Done |
| V4 | Weekly Pattern | Pushed from Morning Replay header | Show 7-night trend | Back |
| V5 | Settings | Pushed from Morning Replay top-right gear | Adjust monitored apps, bedtime, gesture | Back |

### Per-View Spec

One `####` sub-heading per view. Under each, use this exact structure:

```
#### V[ID]: [View Name]
**Purpose**: one line
**Entry**: one line — how the user gets here
**Components** (top → bottom, or z-order for overlays):
- [Component Name]: [behavior / content]
- ...
**States**:
- Default: ...
- Loading: ... (or N/A)
- Empty: ... (or N/A)
- Error: ...
- Permission-denied: ... (or N/A)
- [Concept-specific state]: ...
**Interactions**:
- [gesture] → [result]
- ...
**Navigation**:
- In: [from where, via what action]
- Out: [to where, per possible action]
**Information design**: 1–3 bullets on hierarchy / emphasis / reading order
```

Example (abridged):

```
#### V1: In-App Overlay
**Purpose**: Reduce the scroll reward inside monitored apps after bedtime.
**Entry**: Automatic — monitored app is foregrounded and current time > bedtime.
**Components** (z-order, top → bottom):
- Drift Meter: 2px bar pinned to trailing edge, full height. Shows `[elapsed min] past bedtime → sleep projection [HH:mm]`.
- Desaturation Layer: full-screen, transparent at T=0, opacity ramps with friction schedule.
- Swipe Delay Handler: intercepts vertical pans, delays forward by [0, 150, 250, 400]ms per stage.
- Pause Card: presented at T+45; occupies bottom 40% of screen, 10s long-press-to-dismiss.
**States**:
- Default: overlay inactive (before bedtime OR in non-monitored app). Nothing rendered.
- Armed: bedtime crossed, no monitored app open. Nothing rendered; state tracked only.
- T=0 active: autoplay suppressed, Drift Meter visible, 10% desaturation.
- T+5 active: +150ms swipe delay.
- T+15 active: full grayscale.
- T+45 active: Pause Card presented.
- Permission-denied: Drift Meter hidden; Morning Replay push prompts user to re-grant.
**Interactions**:
- Long-press right edge 600ms → Off-Ramp (V2).
- Tap Pause Card → no-op (dismiss requires long-press).
- Long-press Pause Card 10s → card dismisses, overlay persists.
**Navigation**:
- In: automatic, per Entry.
- Out: monitored app backgrounded, or gesture → V2.
**Information design**: Drift Meter is the only intentional foreground signal. Color shifts amber → red with drift. Numerals use tabular lining figures.
```

Repeat for every view in the inventory.

### Navigation Design

3–6 bullets naming the navigation patterns. Pattern names only ("stack navigation", "full-screen modal", "bottom sheet") — never platform component or API names.

Example:
- Overlay-first product. The app has no persistent tab bar or home.
- Morning Replay and Settings use stack navigation (push / back).
- Off-Ramp presents as a full-screen modal that suppresses the standard swipe-down-to-dismiss.
- Weekly Pattern pushes onto Morning Replay's stack — it is not a modal.
- Off-Ramp gesture is a screen-edge long-press inside the overlay layer, not a system-level gesture; a device shortcut gesture is an alternative per user preference.

## Surface

Four sub-sections. Keep qualitative and tech-free. No pixel values, no hex codes, no specific type sizes, no platform/API/framework names. Stylistic transition timing is stated as a tier — **instant / fast / standard / slow** — and gets its concrete durations and easings in `DESIGN.md`. A number is allowed only when the duration IS the mechanic (a 4s/6s breath cadence, a 10s long-press-to-dismiss), not when it styles a transition.

### Visual Tone

3–6 bullets pulled from concept.md Emotional Design Direction. Concrete adjectives only. If concept says "ghost-like, dark, subtle", the spec says the same.

Example:
- Ghost-like, peripheral. The product is the thing that *happens to* other apps, not a foreground surface.
- Dark by default. Light Mode not supported at MVP.
- Monochrome except for the Drift Meter's amber → red drift signal.
- No gradients, no shadows, no bouncy springs. Motion is linear or ease-out-only.

### System Integration

Bullets stating which system-level capabilities the product depends on and how it reacts to system settings. Abstract and tech-free: capabilities by what they do, system settings by their generic names. The mapping to concrete platform APIs happens in `DESIGN.md` / engineering.

- **Usage observation**: requires system permission to observe usage of user-selected apps (powers monitored-app detection and Friction Glass).
- **Do-not-disturb**: Morning Replay respects it. No push during the night's quiet hours except the morning wake-up.
- **Dark appearance**: required. Product does not render a light theme at MVP.
- **System text scaling**: supported in Morning Replay, Weekly Pattern, Settings. Overlay components use fixed sizes (Drift Meter is a data-dense indicator, not body text).
- **Haptic feedback**: a soft tap at Off-Ramp trigger, a firm pulse at completion. None in Overlay steady state.
- **Screen reader**: Drift Meter announces drift + projection on focus. Off-Ramp audio guidance is primary; visual is supplementary.
- **Reduce motion**: disables desaturation animation; jumps to end state per friction schedule.
- **System shortcuts / voice assistant**: "Pause tonight" exposed as a system-level shortcut.

### Copy Voice

2–4 bullets. Quote 2–3 in-product strings verbatim if the concept models a voice.

Example:
- Quiet and factual. No imperatives, no second person. No "you shouldn't", no "stop", no "don't".
- Time + consequence only: `"47 min past bedtime — projected sleep 12:22"`.
- Numbers first. Most in-app copy leads with a numeral.
- Morning copy may become one degree warmer but never celebratory.

### Motion & Feedback

- Desaturation ramps linearly (standard tier) on each friction-stage transition.
- Swipe delay is not animated — it simply delays the response. No visual feedback that delay was applied.
- Off-Ramp entry: feed audio fades out (fast), visual crossfades to black (slow); breath circle pulses 4s in / 6s out (mechanic timing — the breath cadence).
- All animation respects the system reduce-motion setting → jumps to end state.

## Out of Scope

Flat bulleted list. Each bullet is concrete and functional. Rationale only if non-obvious (one sub-line).

- No alarm clock — defers to the system clock app.
- No sleep-story or meditation library beyond the 3–4 min Off-Ramp audio.
- No hard blocks on monitored apps — Friction Glass dims and slows, never prevents.
- No social features, leaderboards, or partner pairing.
- No daytime activation — product only operates after target bedtime.
- No smart-home integration.
- No smartwatch companion at MVP. *(Deferred — the wrist is where a future nudge could live.)*
- No tablet / desktop support at MVP.

## Open Questions

Include only if there are unresolved decisions the spec cannot make without the user. Each bullet: one line, the question, optionally who should decide.

- Bedtime default: use system Sleep schedule, or require explicit in-app setting? (design)
- Does the Drift Meter appear during the day if a user manually enables "focus now"? (product)

Omit this section entirely if every decision is made.

---

# Translation map: concept.md → UX spec

| concept.md section | UX spec destination | Notes |
|--------------------|-----------------|-------|
| Frontmatter (`concept_name`, `core_job`) | Overview | Title; `core_job` → Core job line |
| Pitch | Overview → Concept line | Compress to ≤ 25 words |
| Strategic Positioning | *discarded* | Strategy plane, upstream |
| Outcome Coverage | *discarded* | Strategy plane |
| Core Mechanisms | Scope → Feature List (one row each); Structure → Core Flows (per mechanic with user action); Skeleton → per-view spec | Every mechanic traces forward |
| Core Loop | Structure → Core Flows (as "Flow A") | Make this the first flow |
| Key Screens | Skeleton → View Inventory + Per-View Spec | Each key screen becomes one view |
| Emotional Design Direction | Surface → Visual Tone + Copy Voice | Lift adjectives verbatim where possible |
| Motivation Design (Octalysis) | *discarded* | Strategy plane |
| What This Concept Does NOT Do | Out of Scope | Drop strategic items; keep functional exclusions |

## Things to omit (recap)

- No "Goals" / "Non-goals" section (replaced by Overview + Out of Scope)
- No user personas
- No metrics, KPIs, or analytics events
- No onboarding spec (permission preconditions appear inline in flows only)
- No pricing, tiers, paywalls
- No technical architecture, data model, API contracts
- No launch plan, release phases, rollout gates
- No "success criteria" beyond the MVP thesis in Overview
