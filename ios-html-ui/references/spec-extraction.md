# Spec → screens: extraction cheat sheet

Read this only when the input **is** a `UX.md` / PRD (Garrett's UX-planes). It maps each section to concrete screen decisions. The mapping serves both outputs: for the **prototype**, flows/interactions become taps and transitions; for the **board**, the same flows become the left-to-right frame order and each state becomes its own frame. Where a note below says "router" / "tap handler," read it as "the prototype's `go()` wiring" — for a board, render those states as separate frames instead.

## Overview

Don't implement anything directly. Use it to sanity-check every later choice against the MVP thesis. If a decision you're about to make would violate the thesis, reconsider.

## Scope > Feature List

Each `F#` feature has a Trigger and a Behavior. If a view you're implementing has a state that depends on a feature, implement that feature's visible side — skip the runtime parts (sensors, permissions, network). Example: a "permission-missing banner" state exists because some feature needs permission; show the banner, don't implement the permission prompt.

## Scope > Content Model

Every field listed is a candidate for a visible element on at least one view. When rendering sample data, use real-sounding values consistent with the Overview's primary user — don't use Lorem Ipsum, and don't use generic "John Smith / 123 Main St." dummy data either. If the persona is a chronic snoozer, the intention text should sound like something a chronic snoozer actually writes.

## Scope > Out-of-Scope Mechanics

Hard "no" list. Do not add any of these back under the guise of "rounding out" the prototype. If you feel the prototype is missing something, look at what's *in scope* and use it better before inventing.

## Structure > Information Architecture

The tree tells you which views are root, which are pushed, which are covers. Match the PRD's presentation style:

- Pushed → standard slide+fade transition
- `fullScreenCover` → no animation, no back gesture, swipe-to-dismiss suppressed

A view that's both pushed *and* covered in different flows (rare) gets the push treatment by default and the cover treatment when reached from the flow that requires it.

## Structure > Core Flows

Each numbered step is a visible transition. "User taps X → system pushes Y" is a tap handler in your code. Conditional branches (3a, 5c, etc.) are state variants of an existing view, not new views.

If a flow has steps that require runtime APIs (camera, motion sensors, notifications), implement the visible affordance (the button, the instruction card) and skip the runtime.

## Structure > Interaction Rules

Read these twice. They constrain interactions in ways that aren't visible from the component list:

- "No swipe-to-dismiss on V4" → suppress the dismissal gesture, don't just omit it
- "Long-press header → push V9" → add a long-press handler, not just a tap
- "Continuous haptic on V4" → haptic is runtime-only; skip gracefully
- "Copy is second-person present-tense" → every string obeys this, no exceptions

## Structure > State Logic

The state transition tables tell you which states share a view and which transitions are visible. Implement the visible ones. Use a simple state machine in JS — a variable and a `render()` function that re-draws based on it.

## Skeleton > View Inventory

Your menu of views to build. Ask the user which to include. Default to 3–5 load-bearing views unless they specify.

## Skeleton > Per-View Spec

Your build checklist per view. Every spec has the same shape:

- **Purpose** → sanity check for what the view is for; don't add components that don't serve it
- **Entry** → where the view is reached from; affects your router
- **Components** → the exact top-to-bottom layout order. Don't rearrange.
- **States** → variants to consider; at minimum implement `default`
- **Interactions** → what each tap does; wire these up
- **Navigation** → where taps go; feeds the router
- **Information design** → the hierarchy — which element reads first, which is anchor, which is secondary

## Skeleton > Navigation Design

Tells you whether it's a tab bar, a single stack, a split view, etc. Respect this — don't add a tab bar to a single-stack app because you think it'd be useful.

## Surface > Visual Tone

Palette, texture, and restraint rules. Pull the accent color name (or description) and what it's reserved for verbatim. If the PRD says "evening surfaces are dark, morning surfaces are bright," implement both when the selected views span both.

## Surface > iOS Platform Conventions

Tells you which surfaces default to dark regardless of system, which support Dynamic Type, which haptic maps to which interaction, etc. Honour the color-mode choice per view. Skip haptics (they're runtime) but don't skip the visible signals that usually accompany them.

## Surface > Copy Voice

The rules that every visible string must follow. If the PRD gives example strings, use them verbatim in the matching view. If you need a string the PRD doesn't provide, write it in the same voice — and if you're unsure, ask rather than guess.

## Surface > Motion & Feedback

Exact timings. Don't invent new transition durations — use the PRD's. If it says "V4 presents with no animation — instantaneous," that means no animation, not "short animation for polish."

## Open Questions

Do not try to answer these. They're the PRD author's explicitly flagged uncertainties — surface them in your closing summary so the user knows what you had to guess when implementing.
