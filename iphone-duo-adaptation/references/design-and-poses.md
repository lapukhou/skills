# Design Principles, Poses & Multitasking on iPhone Duo

Synthesized from Apple's *Design for iPhone Duo*, *Prepare your app for iPhone Duo*, and the Human Interface Guidelines (*Designing for iPhone Duo*, September 2026).

## 1. Hardware Anatomy

iPhone Duo is a folding iPhone with two displays connected by a center hinge:

- **Outer display** (closed): Wider and shorter than a traditional iPhone. The outer front-facing camera sits in the top corner, is always visible, and expands vertically into the **Dynamic Island** for Live Activities, aligned with the vertical control bar on the side.
- **Inner display** (open): Largest, most immersive iPhone canvas. The inner front-facing camera sits behind the display and is **invisible while inactive**; when the camera activates, it becomes an active `.occlusion` reserved region and system UI shifts aside to accommodate it.
- **Center hinge / folding region**: When flat (fully open), the inner display behaves as one continuous canvas. When **partially folded**, a `.division` reserved region activates down the center curve so interactive elements avoid the fold.

## 2. Complete Pose, Size Class & Bar Axis Matrix

Do not build custom layouts per pose. Target **compact width** (outer display / Split View half) and **regular width** (inner display), and verify how each pose behaves:

| Pose / Mode | Horizontal Size Class | Vertical Size Class | Control Bar Axis & Edge | Orientation Lock Honored? | Notes |
|---|---|---|---|---|---|
| **Outer — Portrait** | Compact | Regular | **Vertical** (right edge; fixed to hardware in RTL) | Yes | Wider & shorter than classic iPhone; vertical bar preserves content height |
| **Outer — Landscape / Tent** | Compact | Compact | **Vertical** (side edge; overflows sooner due to short height) | Yes (supporting landscape unlocks tent pose) | Great for hands-free viewing stood on edges |
| **Inner — Landscape** | Regular | Regular | **Vertical** (right edge — consistent vertical height with outer display) | **No** (scales if app locks orientation) | Spacious two-column / split-view canvas |
| **Inner — Portrait** | Regular | Regular | **Horizontal** (classic top & bottom bars) | **No** (scales if app locks orientation) | **Only pose with horizontal bars** (plenty of vertical height) |
| **Partially Folded — Book** (inner landscape) | Regular | Regular | **Vertical** (side edge); center hinge divides left/right halves | No | Curve acts as natural divider; split views equalize panes around the fold |
| **Partially Folded — Tabletop / Laptop** (inner portrait) | Regular | Regular | **Horizontal**; center hinge divides top/bottom halves | No | Top half ideal for media/preview, bottom stable base for tappable controls |
| **50/50 Split View Multitasking** (inner display) | Compact (per half) | Regular | **Vertical on outer edge**: **Left app → Left edge**, **Right app → Right edge** | No (scales if locked) | Controls stay near thumb and away from center divider; creates opposite-side asymmetry |
| **Pinned Picture-in-Picture (PiP)** | Varies (outer/inner) | Shrinks dynamically | Vertical (or horizontal in inner portrait); overflows more as height shrinks | — | Video pins to top; app resizes vertically in real time; partial fold expands video to full top half |

## 3. Designing for the Outer Display (Asymmetry Patterns)

With controls on the trailing edge (or leading edge in left-half Split View), content space is asymmetrical. Choose one of three patterns per screen:

1. **Inset / Offset (Default — recommended for most screens)**
   - Align foreground content to horizontal safe area insets.
   - Content automatically offsets away from the vertical bar, leaving an uninterrupted canvas comparable in proportion to a traditional iPhone.
2. **Full-Display Centered (Immersive, non-scrolling UI only)**
   - Span the entire width with no offset (e.g., Calculator shifts from 4×5 on classic iPhone to 5×4 on iPhone Duo outer display).
   - Valid **only** when the screen does not scroll and no interactive element can be obstructed by the Dynamic Island, status bar, or side bar.
3. **Hybrid (Full-bleed background + inset scrollable foreground)**
   - Extend hero artwork, maps, or headers edge-to-edge behind bars while keeping scrollable foreground content inset to safe areas.
   - **Rule:** Every interactive element must live inside the inset scrollable area so nothing gets covered by side controls.

## 4. Designing for the Inner Display (Don't Just Stretch)

Avoid scaling a compact iPhone layout to fill the wide inner screen. Maintain the exact same information hierarchy and functionality across both displays, and choose the inner-display pattern that fits your app:

1. **Split Views (`NavigationSplitView` / `UISplitViewController`)**
   - Best for hierarchical master-detail apps (e.g., Mail, Notes).
   - Collapses to a single navigation stack on the outer display; surfaces two levels simultaneously on the inner display.
   - Automatically adjusts column widths and margins around the center fold when partially folded (e.g., Notes expands the narrower sidebar pane to 50/50 equality with the detail pane when folded).
   - Keep controls scoped to the pane they affect (e.g., mailbox list actions stay horizontally above the leading pane; message detail actions move to the trailing vertical bar).
2. **Multi-Column / Adaptive Content Reflow**
   - Best for media, detail, or dashboard screens (e.g., Apple Music rearranges vertically stacked artwork + controls into a balanced two-column layout in regular width).
   - Prefer an **even number of columns** in grids so content divides cleanly across the fold when partially folded.
3. **Tab Bar as Sidebar (Information-Dense Apps Only)**
   - Best for apps with deep top-level categories (e.g., Health), **not** every tabbed app.
   - Opt in via `.tabViewStyle(.sidebarAdaptable)` + `.defaultTabBarPlacement(.sidebar)` (SwiftUI) or `tabBarController.sidebar.preferredPlacement = .sidebar` (UIKit).

## 5. Sheet Behavior Across Poses

- **Outer display (default):** Sheets with a toolbar move their bar buttons to the vertical side bar.
- **Outer display (vertical bar disabled):** For control-heavy sheets with only a single toolbar button (e.g., Close), disabling the vertical bar (`toolbarVerticalBehavior(.disabled)` / `preferredVerticalBarBehavior = .disabled`) gives the sheet more width. When disabled, the sheet stops just short of the outer front-facing camera and the status bar repositions itself horizontally.
- **Inner display (default):** Sheets appear centered and use **standard horizontal bars** in both portrait and landscape.
- **Inner display with explicit placement:** Using `presentationPlacement(_:)` (SwiftUI) or `sheetPresentationController.preferredPlacement` (UIKit):
  - `.leading` → remains horizontal (no vertical bar)
  - `.trailing` → receives a vertical bar along the right edge
- **Partially folded:** Sheets automatically slide to one side to avoid resting across the fold curve.

## 6. Fold Avoidance & Tabletop Mode

- **Interactive elements must avoid the fold curve** — buttons resting inside the physical bend are difficult to target.
- **System components handle this automatically**: sheets, alerts, context menus, toolbar buttons, and split views nudge away from the fold. Prefer standard components wherever possible.
- **Scrollable content does not need fold avoidance** — users naturally scroll text and feeds past the hinge.
- **Avoid jarring rearrangements on fold**: move only what is necessary to keep interactive controls visible and tappable; do not make controls vanish or teleport across the screen.
- **Optional tabletop / hands-free layout**: When seated on a table like a laptop (partially folded in portrait), media/preview sits cleanly on the top half while tappable controls rest on the stable bottom half. Use `ArrangementView` (`.overlay` style) / `UIArrangementViewController` (`UIOverlayArrangement`) to get this transition automatically.
  - **Hard rule:** Keep the exact same controls and hierarchy as every other pose — never lock functionality behind a single pose.

## 7. Games & Camera Capture Accessories

- **Games**: You may lock to portrait or landscape, but always fill the display cleanly across poses. Keep text and control sizes consistent when resizing. Prefer adapting the viewport aspect ratio over letterboxing/pillarboxing; if padding is unavoidable, fill the padding area with artwork so the experience feels full screen.
- **Camera capture outer-display accessory** (iOS 27.1+): When running an active camera capture session on the inner display (with the device open), the outer display faces the subject alongside the rear cameras. Apps can register supplementary content (e.g., teleprompter script, countdown, subject framing preview) via `UISceneAccessory.cameraCapture(sceneConfiguration:)` or SwiftUI `.sceneAccessory`.
  - The system decides when/where to present or withdraw it — treat it purely as an enhancement.
  - Keep touch interaction minimal (e.g., single tap to focus); keep all essential capture controls on the inner display.
