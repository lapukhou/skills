# SwiftUI capability probe

The blocking first step of `ios-design-md`. Goal: make the DESIGN.md reflect the
**current** SwiftUI surface for the UI families a design system actually decides —
not stale model knowledge — and record exactly what was verified, when, and how.
Liquid Glass is one family here, not a special case. Satisfies contract D1–D7, G1.

## Why this is mandatory

SwiftUI's component APIs change every release (new tab APIs, toolbar spacers,
button styles, search placement, scroll edge effects, Liquid Glass). A design
system that encodes component patterns from memory drifts from reality exactly
where it's supposed to be the source of truth. Verifying against Apple's live
docs — and stamping a dated snapshot — keeps the artifact honest, reproducible,
and current even right after a release.

This document is itself a *baseline*, not a ceiling. The probe must **confirm,
extend, AND discover** — see Step C. Do not assume this list is complete; new
APIs (e.g. announced at WWDC) should be picked up automatically.

## The probe is design-level, not an API dump

The DESIGN.md is a design document, not an API reference. The probe informs
*which idiomatic component and which modern approach* a section should specify
(e.g. "tab bar minimizes on scroll", "search lives in the toolbar", "primary
action uses glassProminent"). The snapshot records what is verified/available;
the Components & Layout prose then uses those as design decisions. Never paste
raw API signatures into the file.

## Step 0 — Cache check (14-day TTL)

Before probing, check for a recent snapshot (in a DESIGN.md being revised, or one
the user points to). **Reuse it only if** `verifiedVia` is `xcode-mcp` or `web`
AND `verifiedOn` is within `cacheTtlDays` (default 14). Otherwise re-probe.

Override the cache — always re-probe — when there's reason to suspect a release
boundary: a recent or imminent WWDC, a new iOS version in the docs, or the user
asking for fresh/latest. Discovery (Step C) is the whole point; when in doubt,
re-probe rather than trust a stale snapshot.

## Step A — Probe families via the xcode MCP

Use the xcode MCP `DocumentationSearch` (framework: SwiftUI; add UIKit only if a
concept isn't in SwiftUI). Pin the canonical page per family so results are
deterministic rather than semantic-search roulette. Core families (all probed):

| Family | Pinned pages | What to confirm |
|---|---|---|
| **Liquid Glass** | `Applying Liquid Glass to custom views`, `Glass`, `GlassEffectContainer`, `View-styles` | variants, container, transitions, glass button styles, perf budget, clear-glass legibility |
| **Navigation** | `NavigationStack`, `TabView`, `Tab`, `TabSection` | `Tab(role:)`, `tabViewStyle`, sidebar-adaptable, `tabBarMinimizeBehavior` |
| **Toolbars** | `ToolbarItem`, `ToolbarSpacer`, `View-Toolbars` | placements, `ToolbarSpacer(.fixed/.flexible)`, grouping, `toolbarBackground` |
| **Buttons & controls** | `PrimitiveButtonStyle`, `ButtonBorderShape`, `ControlSize`, Toggle/Slider/Stepper styles | `.borderedProminent/.bordered/.glass/.glassProminent/.plain`, `controlSize`, `buttonBorderShape`, `role:` |
| **Search** | `searchable(text:placement:)`, `SearchFieldPlacement` | placements, search-as-tab role, `searchToolbarBehavior` |
| **Presentations** | `presentationDetents`, `presentationBackground`, `sheet` | detents, glass presentation background, drag indicator |
| **Lists & scroll** | `listStyle`, `scrollEdgeEffectStyle`, `contentMargins`, `swipeActions` | list styles, swipe actions, content margins, scroll edge effects |

Run one focused query per family (plus the glass queries already known). Capture
the **availability (`since:` OS version)** for each capability — it feeds the
reconcile.

## Step B — Confirm / extend the baseline

For each family, treat the table above as the baseline the probe must confirm. If
the docs show an additional modern API in scope, add it; if something is
deprecated/removed, drop it and note it.

## Step C — Discover the new (the WWDC-proof part)

Don't stop at the baseline. Actively look for what's newer than this document:

1. **Read the latest OS version from the docs**, don't hardcode it. Query
   "what's new in SwiftUI" / the SwiftUI Updates / release-notes page and note
   the newest version that appears → `latestKnownOS`.
2. For each family, scan for symbols/modifiers tagged with that newest version
   (or marked **Beta**). Anything not already in the baseline goes into
   `discovered[]` with its `since:` and a short note.
3. Treat beta/just-announced APIs honestly: list them, mark `beta: true`, and let
   the reconcile (Step E) decide whether they're usable at the project's target.

This is what makes the probe survive a WWDC: the baseline is what we know today;
`discovered[]` is whatever Apple shipped since.

## Step D — Capture cross-cutting facts

- **Performance budget** — Apple warns too many glass containers degrade
  rendering. Feed into Components/Do's-and-Don'ts.
- **Reduce Transparency** — every glass/material surface needs an opaque
  fallback. Set `reduceTransparencyFallback: required` (D5) and state it in the
  Accessibility section.

## Step E — Stamp the snapshot

Write a single `swiftui` block into the front matter (D2). Each capability
carries its `since:` OS so the reconcile is per-API:

```yaml
swiftui:
  verifiedVia: xcode-mcp          # xcode-mcp | web | model-knowledge(!)
  verifiedOn: "YYYY-MM-DD"
  cacheTtlDays: 14
  latestKnownOS: "iOS 26"         # newest OS observed in docs (read, not assumed)
  capabilities:
    liquidGlass:
      - { api: glassEffect, since: "iOS 26" }
      - { api: glass.clear, since: "iOS 26" }
      - { api: glassEffectContainer, since: "iOS 26" }
      - { api: buttonStyle.glassProminent, since: "iOS 26" }
    navigation:
      - { api: Tab(role:), since: "iOS 18" }
      - { api: tabBarMinimizeBehavior, since: "iOS 26" }
    toolbars:
      - { api: ToolbarSpacer, since: "iOS 26" }
    buttons:
      - { api: controlSize, since: "iOS 15" }
      - { api: buttonBorderShape, since: "iOS 15" }
    search:
      - { api: searchable.placement, since: "iOS 15" }
    presentations:
      - { api: presentationDetents, since: "iOS 16" }
      - { api: presentationBackground, since: "iOS 16.4" }
    lists:
      - { api: scrollEdgeEffectStyle, since: "iOS 26" }
  discovered: []                  # NEW/post-WWDC APIs beyond the baseline
  reduceTransparencyFallback: required
```

`verifiedVia` must honestly reflect the source (D3). `verifiedOn` drives the
cache. `discovered[]` is empty only if the probe genuinely found nothing new.

## Step F — Reconcile with the deployment target (D4)

Default `minTarget` is iOS 26 unless the user says otherwise. For every
capability, compare `since:` to `minTarget`: anything newer must be gated behind
`if #available(...)` with an opaque/tiered fallback, or dropped — and the prose
must say so. This generalizes the old glass-only reconcile to all families.

## Step G — If the xcode MCP is unavailable

Do NOT silently fall back to model knowledge (G1). Ask the user to choose:

1. **Wait / enable the MCP** (preferred) → `verifiedVia: xcode-mcp`.
2. **Verify via the web** — WebFetch/WebSearch on developer.apple.com → `verifiedVia: web`.
3. **Proceed on model knowledge** — `verifiedVia: model-knowledge(!)` + a
   staleness note in the prose. May be out of date — especially risky right
   after a release.

Suggested phrasing: "I can't reach the Xcode documentation MCP, which I use to
verify the current SwiftUI APIs (tab bars, toolbars, buttons, Liquid Glass,
etc.). How do you want to proceed — (1) wait while you enable it, (2) let me
check Apple's docs on the web, or (3) proceed on my existing knowledge (I'll mark
the component sections as unverified)?"
