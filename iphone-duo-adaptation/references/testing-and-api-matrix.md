# API Availability Matrix & Xcode Device Hub Verification

All API signatures and `@available` versions below were verified directly against the **Xcode 27.2 (iOS 27.2) SDK** headers and `.swiftinterface` modules.

## 1. Compiler-Verified API Availability Matrix

| Capability | SwiftUI API | UIKit API | Min iOS |
|---|---|---|---|
| **Vertical bar opt-out** | `View.toolbarVerticalBehavior(_:)` (`ToolbarVerticalBehavior`: `.automatic`, `.disabled`) | `UIViewController.preferredVerticalBarBehavior` (`UIVerticalBarBehavior`: `.automatic`, `.disabled`), `childForPreferredVerticalBarBehavior`, `setNeedsUpdateOfVerticalBarConfiguration()` | **iOS 27.1** |
| **Toolbar item axis behavior** | `ToolbarContent.axisBehavior(_:)` (`ToolbarItemAxisBehavior`: `.automatic`, `.horizontalOnly`, `.verticalPreferred`) | `UIBarButtonItem.axisBehavior` (`UIBarButtonItem.AxisBehavior`: `.automatic`, `.horizontalOnly`, `.verticalPreferred`) | **iOS 27.1** |
| **Tab bar vs toolbar compression** | `View.toolbarVerticalCompressionBehavior(_:)` (`ToolbarVerticalCompressionBehavior`: `.automatic`, `.prefersTabBar`, `.prefersToolbarItems`) | `UINavigationItem.verticalBarCompressionBehavior` (`UIVerticalBarCompressionBehavior`: `.automatic`, `.prefersTabBar`, `.prefersBarItems`) | **iOS 27.1** |
| **Vertical bar edge detection** | `@Environment(\.toolbarVerticalEdge)` (`HorizontalEdge?`) | `UITraitCollection.verticalBarEdge` (`UIVerticalBarEdge`: `.unspecified`, `.leading`, `.trailing`) + `UITraitCollection.systemTraitsAffectingVerticalBarEdge` | **iOS 27.1** |
| **Reserved regions** | `GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)` (`ReservedRegion`, `.occlusion`, `.division`, `.includeInactive`) | `UIView.reservedRegions(kind:options:)` (`UIView.ReservedRegion`, `.occlusion`, `.division`, `.includeInactive`) | **iOS 27.1** |
| **Arrangement views** | `ArrangementView(primary:secondary:)`, `.arrangementViewStyle(.split / .overlay)`, `.axes(_:)`, `.overlayArrangementEdge(_:)`, `.splitArrangementLayoutRatio(_:)` | `UIArrangementViewController`, `UISplitArrangement`, `UIOverlayArrangement` | **iOS 27.1** |
| **Camera capture outer accessory** | `View.sceneAccessory` (iOS 27.0+) | `UISceneAccessory.cameraCapture(sceneConfiguration:)`, `UIViewController.registerSceneAccessory(_:)` | **iOS 27.1** (registration 27.0) |
| **Toolbar visibility priority** | `ToolbarContent.visibilityPriority(_:)` (`ToolbarItemVisibilityPriority`: `.automatic`, `.low`, `.high`, `init(higherThan:)`, `init(lowerThan:)`) | `UIBarButtonItem.visibilityPriority` (`UIBarButtonItemVisibilityPriority`: `.standard`, `.low`, `.high`, `init(higherThan:)`, `init(lowerThan:)`) | **iOS 27.0** |
| **Pinned trailing prominent item** | `ToolbarItem(placement: .topBarPinnedTrailing)` | `UINavigationItem.pinnedTrailingGroup` | SwiftUI **27.0** / UIKit **16.0** |
| **System overflow consolidation** | `ToolbarOverflowMenu { }` / `View.toolbarOverflowMenu { }` | `UINavigationItem.additionalOverflowItems` (`UIDeferredMenuElement?`) | SwiftUI **27.0** / UIKit **16.0** |
| **Inner-display sidebar tab bar** | `View.defaultTabBarPlacement(.sidebar)` (paired with `.tabViewStyle(.sidebarAdaptable)`) | `UITabBarController.sidebar.preferredPlacement = .sidebar` | **iOS 27.0** |
| **Sheet placement (inner display)** | `View.presentationPlacement(_:)` (`PresentationPlacement`: `.automatic`, `.center`, `.leading`, `.trailing`) | `UISheetPresentationController.preferredPlacement` (`UISheetPresentationController.Placement`: `.automatic`, `.center`, `.leading`, `.trailing`) | **iOS 27.0** |
| **Concentric screen corners** | `ConcentricRectangle` (`.concentric`, `.concentric(minimum:)`) | `UIView.cornerConfiguration = .corners(radius: .containerConcentric())` | **iOS 26.0** |
| **Toolbar item badges** | `View.badge(_:)` on toolbar buttons | `UIBarButtonItem.badge` (`UIBarButtonItem.Badge`: `.count(_:)`, `.string(_:)`, `.indicator()`) | **iOS 26.0** (UIKit) / **iOS 15–16** (SwiftUI) |

### Availability Gating Pattern (When Deployment Target < 27.1)

For SwiftUI toolbars, branch inside `.toolbar { ... }` (SwiftUI supports `if #available` directly in toolbar builders), and wrap view modifiers in small helper `ViewModifier`s or `View` extensions so call sites stay clean:

```swift
extension View {
    @ViewBuilder
    func duoPreferToolbarItems() -> some View {
        if #available(iOS 27.1, *) {
            self.toolbarVerticalCompressionBehavior(.prefersToolbarItems)
        } else {
            self
        }
    }

    @ViewBuilder
    func duoDisableVerticalBar() -> some View {
        if #available(iOS 27.1, *) {
            self.toolbarVerticalBehavior(.disabled)
        } else {
            self
        }
    }
}
```

## 2. Xcode Device Hub Verification Checklist

Open the app in **Xcode 27.1+** targeting the **iPhone Duo** simulator in **Device Hub**:
- Use the bezel buttons below the canvas: **Rotate**, **Closed**, **Partially Open**, **Open**.
- Hold **`Option`** while dragging the slider below the bezel to test arbitrary fold angles.
- To test **50/50 Split View**: open iPhone Duo to the inner display, drag the app via the **home indicator** at the bottom to the **left drop zone**, then repeat dragging to the **right drop zone**.

### Pose & Multitasking Matrix to Verify Screen-by-Screen

| # | Scenario | What to Inspect |
|---|---|---|
| 1 | **Outer — Portrait** | App fills full edge-to-edge (no legacy gap); vertical bar appears on trailing edge; all foreground controls clear the vertical bar, status bar, camera, and Dynamic Island; corners match bezel concentrically. |
| 2 | **Outer — Landscape (Tent)** | App rotates cleanly (if landscape supported); vertical bar overflows smoothly without clipping; overflow menu displays **both icon and title** for every item; tab bar vs. toolbar compression matches screen intent. |
| 3 | **Inner — Landscape** | Layout upgrades (split view, multi-column, or sidebar — NOT stretched compact UI); vertical bar stays on trailing edge (only detail column in split views); no controls duplicated or lost. |
| 4 | **Inner — Portrait** | Bars smoothly return to **horizontal** top/bottom positions; same controls remain discoverable in consistent relative order. |
| 5 | **Partially Folded — Book** | Split view panes equalize cleanly around the hinge; sheets/alerts/menus nudge out of the fold; custom interactive elements avoid `.division` reserved region; no jarring layout jumps when scrubbing fold angle (`Option` + drag). |
| 6 | **Partially Folded — Tabletop** | Media/canvas sits cleanly on top half; interactive controls rest comfortably on bottom half; `ArrangementView` `.overlay` splits cleanly; all features remain available. |
| 7 | **Split View — Left Half** | Vertical bar moves to the **left/leading edge**; foreground content respects left safe area inset & asymmetric margins; nothing clipped under the left bar. |
| 8 | **Split View — Right Half** | Vertical bar sits on the **right/trailing edge**; no leftover left-side assumption; layout updates cleanly when dragging between left and right halves. |
| 9 | **Pinned PiP + Partial Fold** | App resizes vertically in real time beneath pinned PiP video; bars overflow according to `visibilityPriority` and compression behavior without overlapping content. |
| 10 | **Sheets (Outer & Inner)** | Outer sheet toolbar lays out vertically (or cleanly horizontally if opted out for single-button sheet, stopping short of outer camera); inner sheet centers with horizontal bar; `.trailing` sheet gets vertical bar, `.leading` does not; sheet avoids fold when partially folded. |
| 11 | **Keyboard Open** | Keyboard accessory bars stay attached to the keyboard (do not jump to the vertical bar); vertical bar overflows cleanly as height shrinks. |
| 12 | **RTL Pseudolanguage** | Launch with `-AppleTextDirection YES -NSForceRightToLeftWritingDirection YES`: content mirrors properly while the hardware-aligned vertical bar stays fixed on the same physical edge; custom `ReservedRegion` layouts align accurately. |
| 13 | **Accessibility** | Enable **Reduce Transparency** → verify custom vertical toolbar views remain legible over the vertical bar background. Test Dynamic Type (AX sizes) and VoiceOver navigation order across vertical bars and split panes. |

## 3. Official Apple References

- **Apple Developer Videos (September 2026)**:
  - *Prepare your app for iPhone Duo* (`https://www.youtube.com/watch?v=qsd-VwqmZvI`)
  - *Design for iPhone Duo* (`https://www.youtube.com/watch?v=do3UqxfYc3I`)
  - *Raise the bar with iPhone Duo* (`https://www.youtube.com/watch?v=2y6xvya0b8M`)
  - Companion Tech Talks referenced by Apple: *Leverage Multiple Displays and Screens on iPhone Duo*, *Strike a Pose with Adaptive Layouts on iPhone Duo*
- **Apple Documentation & HIG (accessible via Xcode MCP `DocumentationSearch`)**:
  - Human Interface Guidelines: `Designing for iPhone Duo`
  - Xcode: `Interacting with your app in Device Hub`
  - SwiftUI / UIKit: `ReservedRegion` / `UIView.ReservedRegion`, `ArrangementView` / `UIArrangementViewController`, `ToolbarVerticalBehavior` / `UIVerticalBarBehavior`, `ToolbarItemAxisBehavior` / `UIBarButtonItem.AxisBehavior`, `ToolbarVerticalCompressionBehavior` / `UIVerticalBarCompressionBehavior`, `ToolbarItemVisibilityPriority` / `UIBarButtonItemVisibilityPriority`, `ToolbarOverflowMenu` / `UINavigationItem.additionalOverflowItems`, `EnvironmentValues.toolbarVerticalEdge` / `UITraitCollection.verticalBarEdge`, `PresentationPlacement` / `UISheetPresentationController.Placement`, `ConcentricRectangle` / `UICornerConfiguration`, `UISceneAccessory`
  - Technotes: `TN3208` (Launch Screen / `ITMS-90870`), `TN3192` (`UIRequiresFullScreen` migration), `TN3210` (iPhone Mirroring)
