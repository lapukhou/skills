---
name: iphone-duo-adaptation
description: >-
  Audit, design, and adapt an iOS app (SwiftUI or UIKit) for Apple's foldable
  iPhone Duo (iOS 27.1+ / Xcode 27.1+). Use this skill whenever the user asks to
  prepare, optimize, modernize, or test an iOS app for iPhone Duo or Apple's
  foldable iPhone — including vertical navigation/toolbars/tab bars, asymmetric
  safe areas and layout margins, fold avoidance, ReservedRegion, ArrangementView,
  Split View multitasking, pinned PiP resizing, adaptive inner/outer display
  layouts, sheet placement, concentric screen corners, or Device Hub pose
  testing. Triggers include: "iPhone Duo", "foldable iPhone", "адаптировать под
  iPhone Duo", "поддержка iPhone Duo", "складной iPhone", "vertical toolbar /
  vertical bar", "toolbarVerticalBehavior", "axisBehavior", "ReservedRegion",
  "ArrangementView", "Device Hub poses", "fold avoidance". Not for Android
  foldables, macOS/visionOS porting, or App Store Connect release operations.
---

# iPhone Duo Adaptation

Adapt any SwiftUI or UIKit iOS app so it feels native across every **iPhone Duo** display, pose, and multitasking state — built on Apple's iOS 27.1+ SDK, Human Interface Guidelines, and the three official Apple launch sessions (*Prepare your app for iPhone Duo*, *Design for iPhone Duo*, and *Raise the bar with iPhone Duo*).

## Core Mental Model

iPhone Duo has two displays (a wider, shorter **outer display** with an always-present corner camera and vertical Dynamic Island; a spacious **inner display** with an under-display camera visible only when active and a center **hinge/fold**), plus **50/50 Split View multitasking** and **pinned Picture-in-Picture**.

- **It is still an iPhone.** Keep iOS patterns and a single continuous app experience across both displays. Never tie features or navigation hierarchy to a specific pose.
- **Target two horizontal size classes, not poses.** Design around **compact width** (outer display, Split View halves) and **regular width** (inner display) using dynamic safe areas and layout margins — never fixed widths, screen metrics, idiom checks, or interface orientation checks.
- **Controls move to the vertical edge.** To preserve vertical space and thumb reach, navigation controls, toolbars, tab bars, the status bar, and the Dynamic Island move to a shared vertical bar on the side in every pose **except inner display in portrait** (which keeps standard horizontal bars).
- **Safe areas and margins are asymmetric.** In 50/50 Split View, the left app's vertical bar sits on the **left** edge and the right app's on the **right** edge. In RTL languages, the vertical bar stays fixed to the hardware edge while content adapts around it.
- **System components handle fold avoidance automatically.** Alerts, sheets, context menus, toolbars, and split views nudge out of the fold curve. Use `ArrangementView` / `UIArrangementViewController` or `ReservedRegion` only when custom UI needs fold or camera awareness.

## SDK Opt-In Progression

| Built With | Outer Display | Inner Display | Vertical Bars |
|---|---|---|---|
| Pre-iOS 27 SDK | Uses area to the left of status bar & camera | Letterboxed/familiar iPhone aspect ratio | No |
| **iOS 27.0 SDK** | Resizable | Extends to the left of the inner status bar | No |
| **iOS 27.1+ SDK** (Xcode 27.1+) | Full edge-to-edge | Full edge-to-edge | **Yes** — standard container bars move to the vertical edge |

If the app's `IPHONEOS_DEPLOYMENT_TARGET` is below `27.1` (or `27.0`), gate every new API with `#available(iOS 27.1, *)` or `#available(iOS 27.0, *)` — exact availability table in `references/testing-and-api-matrix.md`.

## Adaptation Workflow

Work through these six phases in order. Skip a phase only if the user explicitly scopes the request (e.g., "audit my toolbars only").

### Phase 1: Baseline & Project Audit

Run the read-only readiness scanner first to build a complete inventory of project settings, blockers, and UI surfaces:

```bash
python3 scripts/audit_duo_readiness.py /path/to/ios-project
```

Verify three project-level prerequisites (read-only first — do not silently mutate `Info.plist`):
1. **Launch screen declared** (`UILaunchScreen`, `UILaunchStoryboardName`, or `INFOPLIST_KEY_UILaunchScreen_Generation`) — required for resizing; missing it causes App Store rejection (`ITMS-90870`) on iOS 27+.
2. **`UIRequiresFullScreen`** — iPhone Duo still resizes when opened/closed and scales on the inner display (including Split View) if orientation-locked. **Do not delete `UIRequiresFullScreen` until layouts actually resize cleanly**, and do not add `UIRequiresFullScreenIgnoredStartingWithVersion` without developer approval.
3. **Supported orientations** — the **outer display** honors `UISupportedInterfaceOrientations` (supporting landscape enables tent mode on a table), while the **inner display ignores it** and scales apps that lock orientation.
4. **Deployment target** — record `IPHONEOS_DEPLOYMENT_TARGET` so you apply exact `#available(iOS 27.0, *)` / `#available(iOS 27.1, *)` guards on all new APIs.

> If Apple's built-in Xcode `app-resizability` skill is available and the codebase has heavy legacy UIKit/ObjC debt (`UIScreen.main`, `interfaceOrientation`, `userInterfaceIdiom`, `AppDelegate` scene migration, legacy layout guides), pair this skill with `app-resizability` for the bulk mechanical refactor, then continue Phases 2–6 here for iPhone Duo–specific architecture, vertical bars, fold layouts, and verification.

### Phase 2: Flexible Layouts, Size Classes & Concentricity

Eliminate display assumptions and make both displays intentional — not a stretched phone layout. Read `references/layout-safe-areas-and-regions.md` and `references/design-and-poses.md` for patterns and code.

1. **Replace global screen / idiom / orientation checks**:
   - Remove `UIScreen.main` (ambiguous on dual-display, slated for deprecation) → use SwiftUI `@Environment` / `GeometryProxy`, UIKit `traitCollection` / `view.bounds`, or `windowScene.screen` when a screen reference is truly needed.
   - Replace `userInterfaceIdiom` and `interfaceOrientation` layout branches with `horizontalSizeClass` / `verticalSizeClass` (SwiftUI) or `traitCollection` (UIKit).
2. **Adopt concentric screen corners** (iOS 26+, updated for iPhone Duo screen shapes):
   - SwiftUI: `ConcentricRectangle` (with `.concentric` or `.concentric(minimum:)`) instead of hardcoded corner radii on edge-adjacent surfaces.
   - UIKit: `view.cornerConfiguration = .corners(radius: .containerConcentric())`.
3. **Design outer display asymmetry intentionally** (pick per screen):
   - **Inset (default)**: align foreground content to horizontal safe area insets so nothing sits under the vertical bar.
   - **Full-bleed non-scrolling**: center visual/immersive non-scrolling UI across the full display (e.g., Calculator) only when no interactive control can collide with the right-side bar, camera, or Dynamic Island.
   - **Hybrid**: full-bleed background/header + inset scrollable foreground (every interactive element stays inside the inset scrollable area).
4. **Elevate the inner display (regular width)** while preserving identical hierarchy and feature parity:
   - **Split views**: `NavigationSplitView` / `UISplitViewController` — collapses to a single stack on the outer display, shows tiled/overlay columns on the inner display, and automatically adjusts pane widths around the fold.
   - **Adaptive content reflow**: vertically stacked compact layouts expand to two-column layouts in regular width (e.g., Music).
   - **Sidebar tab navigation** (only for information-dense apps like Health): SwiftUI `.tabViewStyle(.sidebarAdaptable)` + `.defaultTabBarPlacement(.sidebar)` (note: `defaultTabBarPlacement` for iPhone/iPhone Duo, NOT `defaultAdaptableTabBarPlacement` which is iPadOS-only); UIKit `tabBarController.sidebar.preferredPlacement = .sidebar`.

### Phase 3: Vertical Bars, Toolbars & Overflow

This is the highest-impact iPhone Duo upgrade. Read `references/vertical-bars-and-toolbars.md` for every API signature, container rule, and code snippet.

1. **Use container-managed bars only**:
   - SwiftUI: `.toolbar` inside `NavigationStack` / `NavigationSplitView` and `TabView`.
   - UIKit: `UINavigationController` (`navigationItem`, `viewController.setToolbarItems(_:animated:)`) and `UITabBarController`.
   - Standalone `UIToolbar`, `UINavigationBar`, or `UITabBar` subviews **do not participate** in vertical bars — migrate them to container-managed bars or use `ReservedRegion`.
2. **Respect container participation rules**:
   - Only containers along the outer display edge move items vertically.
   - In split views, **only the detail column** gets a vertical bar; sidebar/supplementary columns keep horizontal bars so controls stay near the content they affect. Expanded inspectors do not get their own vertical bar.
   - Sheets: outer display → vertical toolbar by default; inner display centered → horizontal toolbar; inner display with `presentationPlacement` / `sheetPresentationController.preferredPlacement` → `.leading` has no vertical bar, `.trailing` gets one.
3. **Audit item order (top → bottom in vertical bar)**:
   - Primary navigation first: automatic Back button, or custom Back/Close via `.cancellationAction` (SwiftUI) / leading item with `leftItemsSupplementBackButton = false` (UIKit).
   - Prominent actions next (e.g., Done): `.topBarPinnedTrailing` (SwiftUI) / `navigationItem.pinnedTrailingGroup` (UIKit).
   - Group related items (`ToolbarItemGroup` / `UIBarButtonItemGroup`) instead of manual spacing; flexible spacers collapse to zero size on the vertical axis while fixed spacers keep minimum width.
4. **Optimize items for fixed-width vertical bars**:
   - **Always provide both a symbol AND a title** (`Label` / `UIBarButtonItem(title:image:...)`) — vertical bars render symbols while overflow menus display both title and icon.
   - Minimize text-only and text+icon items: replace inline counters with the iOS 26 badge API (`.badge(...)` / `UIBarButtonItem.Badge`). Keep text horizontal only when it carries standalone data (e.g., a `$42.00` cart total) or is a wide control (segmented control).
   - Configure **Axis Behavior** (iOS 27.1+):
     - `.axisBehavior(.horizontalOnly)` / `item.axisBehavior = .horizontalOnly` for custom items that toggle between symbol and text (system `EditButton` does this automatically).
     - `.axisBehavior(.verticalPreferred)` / `item.axisBehavior = .verticalPreferred` for custom views that implement a vertical-width-friendly representation.
   - Adapt custom views with `@Environment(\.toolbarVerticalEdge)` (SwiftUI) or `traitCollection.verticalBarEdge` + `registerForTraitChanges(UITraitCollection.systemTraitsAffectingVerticalBarEdge)` (UIKit). Verify legibility with **Reduce Transparency** enabled (vertical bars have no default scroll edge effect, but gain a background when Reduce Transparency is on).
5. **Configure compression & overflow**:
   - **Tab bar vs. toolbar compression** (iOS 27.1+): default `.automatic` / `.prefersTabBar` compresses toolbar items first (navigation-focused screens); set `.toolbarVerticalCompressionBehavior(.prefersToolbarItems)` or `navigationItem.verticalBarCompressionBehavior = .prefersBarItems` on task-oriented screens to minimize the tab bar first.
   - **Consolidate custom overflow menus** into the system menu via `ToolbarOverflowMenu` / `.toolbarOverflowMenu { }` (SwiftUI) or `navigationItem.additionalOverflowItems` (UIKit). Reserve `ellipsis` (`...`) strictly for system overflow; give other menus distinct symbols.
   - **Assign visibility priorities** (`.high`, `.automatic`/`.standard`, `.low`, or relative `init(higherThan:)` / `init(lowerThan:)`) — prioritize groups first, then items within groups. Keep frequent actions (Compose, New Note) and status-bearing badged items visible longest. Default overflow order is bottom → top.
6. **Opt out ONLY when truly justified**:
   - Use `.toolbarVerticalBehavior(.disabled)` (SwiftUI) or override `preferredVerticalBarBehavior` → `.disabled` (UIKit) only for single-page, bottom-heavy non-scrolling layouts (e.g., Calculator) or control-heavy sheets with a single bar item (e.g., Close). Treat this as a stable screen choice — never toggle it dynamically on view state (use `toolbarVisibility` to hide bars instead).

### Phase 4: Asymmetric Safe Areas, Fold Avoidance & Reserved Regions

Read `references/layout-safe-areas-and-regions.md` for full SwiftUI & UIKit examples.

1. **Handle left and right safe area insets and layout margins independently**:
   - Foreground/interactive content stays inside safe area (SwiftUI default; UIKit `safeAreaLayoutGuide` / `safeAreaInsets`).
   - Background/full-bleed artwork extends edge-to-edge (`.ignoresSafeArea()` / `view.bounds`).
   - Never assume `safeAreaInsets.left == safeAreaInsets.right` or take `max(left, right)` symmetrically — doing so wastes space or pushes content off-center/under the bar in Split View.
2. **Adopt Arrangement Views (iOS 27.1+) where layouts pair two panes**:
   - SwiftUI `ArrangementView(primary:secondary:)` with `.arrangementViewStyle(.split)` (side-by-side or stacked based on aspect ratio + fold) or `.arrangementViewStyle(.overlay)` (layered normally, splits cleanly across the fold when partially folded — ideal for media + tabletop controls).
   - UIKit `UIArrangementViewController` with `UISplitArrangement` / `UIOverlayArrangement`.
   - **Keep navigation outside arrangement views** (`NavigationSplitView`/`TabView` wrap `ArrangementView`, not the reverse).
3. **Query Reserved Regions (iOS 27.1+) for custom edge-to-edge or fold-aware UI**:
   - Two kinds: `.occlusion` (outer/inner cameras, Dynamic Island, window controls) and `.division` (fold hinge).
   - SwiftUI: `proxy.reservedRegions(kind:options:layoutDirectionBehavior:)` inside `GeometryReader` (mirrors automatically for RTL by default; pass `.fixed` for hardware-absolute coordinates).
   - UIKit: `view.reservedRegions(kind:options:)`. Pass `.includeInactive` if you need inactive regions (such as the under-display inner camera before activation or flat hinge).
   - Keep interactive elements clear of the fold curve; scrollable content does not need fold avoidance. In grid layouts, prefer an even column count so content splits cleanly across the hinge. Avoid extreme rearrangements when folding.
4. **Optional: Camera capture outer-display accessory (iOS 27.1+)**:
   - For camera/teleprompter/recording apps running capture on the inner display, optionally show subject-facing content on the outer display via `UISceneAccessory.cameraCapture(sceneConfiguration:)` (`registerSceneAccessory(_:)`) or SwiftUI `.sceneAccessory`. Treat it strictly as an enhancement — all essential controls stay on the inner display.

### Phase 5: Verify in Xcode Device Hub

Use **Device Hub** in Xcode 27.1+ with the **iPhone Duo** simulator (bezel controls: Closed, Partially Open, Open, Rotate; hold `Option` while dragging the slider for arbitrary fold angles). Run through the full verification matrix in `references/testing-and-api-matrix.md`:

- Outer display: Portrait + Landscape (tent pose)
- Inner display: Landscape (vertical bar) + Portrait (horizontal bars)
- Partially folded: Book pose (vertical fold) + Tabletop/Laptop pose (horizontal fold)
- 50/50 Split View multitasking: drag home indicator to **left half AND right half** (verifies both left-edge and right-edge vertical bars!)
- Pinned PiP at top + partially folded (real-time vertical resize + overflow)
- Keyboard open (accessory bars stay on keyboard; vertical bar overflows gracefully)
- RTL pseudolanguage (content flips, hardware-aligned vertical bar stays on same physical edge)
- Accessibility: **Reduce Transparency** on (vertical bar background legibility), Dynamic Type, VoiceOver

### Phase 6: Deliver Adaptation Report

Summarize changes clearly so the developer can review and run Device Hub verification:
- **Prerequisites & SDK status** (`IPHONEOS_DEPLOYMENT_TARGET`, launch screen, orientations, `UIRequiresFullScreen` status)
- **Resizability & layout changes** (removed `UIScreen.main`/idiom/orientation checks, concentricity, inner/outer layout adaptations)
- **Bar & toolbar updates** (container migration, item ordering, symbols+titles, badges, `axisBehavior`, `visibilityPriority`, compression, overflow consolidation, any `.disabled` opt-outs with rationale)
- **Safe area, fold & reserved region updates** (asymmetry fixes, `ArrangementView`, `ReservedRegion`)
- **Availability guards added** (`#available(iOS 27.0, *)` vs `#available(iOS 27.1, *)`)
- **Remaining Device Hub test checklist** (specific screens/poses to inspect visually)

## Critical Pitfalls

1. **Rebuilding with iOS 27.0 instead of 27.1+** — iOS 27.0 enables resizing, but vertical bars, `ReservedRegion`, `ArrangementView`, `axisBehavior`, and `toolbarVerticalCompressionBehavior` require the **iOS 27.1+ SDK** (Xcode 27.1+).
2. **Using standalone `UIToolbar` / `UINavigationBar` / `UITabBar`** — custom subviews never join the vertical bar; only container-managed bars do.
3. **Assuming symmetric safe areas** — testing only full-screen outer display misses Split View where the left app's vertical bar moves to the **left** edge. Always test both Split View halves.
4. **Calling `defaultAdaptableTabBarPlacement(.sidebar)` for iPhone Duo** — that modifier is iPadOS-only and ignored on iPhone. Use `defaultTabBarPlacement(.sidebar)` on iPhone Duo.
5. **Omitting titles on symbol-only toolbar items** — vertical bars show the symbol, so missing titles look fine until landscape/keyboard/PiP triggers the overflow menu and leaves broken/blank labels.
6. **Forgetting `sourceView` precedence on sheets** — `UISheetPresentationController.preferredPlacement` is silently ignored when `sourceView` is non-nil.
7. **Toggling `toolbarVerticalBehavior` on view state** — causes jarring status-bar axis and safe-area reflow animations. Keep it stable per screen; use `toolbarVisibility(_:for:)` to hide bars.
8. **Deleting `UIRequiresFullScreen` prematurely** — verify all screens resize cleanly before removing it, and never set `UIRequiresFullScreenIgnoredStartingWithVersion` without explicit developer consent.
9. **Using `UIBarButtonItem.axisBehavior = .horizontalOnly` without realizing what happens when no horizontal bar exists** — per SDK docs, if an item only supports horizontal bars and no horizontal bar is present, it is not shown; keep related toggling items grouped intentionally.
10. **Gating functionality to a pose** — tabletop or inner-display layouts may optimize ergonomics, but every action and navigation level must remain reachable in all poses.

## Reference Documents

- `references/design-and-poses.md` — Hardware anatomy, complete pose/size-class/bar-axis matrix, outer asymmetry patterns, inner display strategies, sheet behavior, fold avoidance, games, and camera accessories.
- `references/vertical-bars-and-toolbars.md` — Complete SwiftUI & UIKit guide for vertical bars, item ordering, `axisBehavior`, badges, `toolbarVerticalEdge` / `verticalBarEdge`, compression, `ToolbarOverflowMenu` / `additionalOverflowItems`, `visibilityPriority`, and opt-out rules.
- `references/layout-safe-areas-and-regions.md` — Resizability foundations, asymmetric safe areas & layout margins, `ConcentricRectangle` / `UICornerConfiguration`, `ArrangementView` / `UIArrangementViewController`, `ReservedRegion`, and `UISceneAccessory`.
- `references/testing-and-api-matrix.md` — Compiler-verified iOS 16/26/27.0/27.1 API availability table, `#available` gating patterns, full Xcode Device Hub verification checklist, and Apple session/doc links.
- `scripts/audit_duo_readiness.py` — Zero-dependency read-only scanner for Xcode project prerequisites, resizability blockers, asymmetric safe-area hazards, and toolbar/navigation inventory.
