# Layouts, Safe Areas, Arrangement Views & Reserved Regions

Synthesized from Apple's *Prepare your app for iPhone Duo*, Human Interface Guidelines (*Designing for iPhone Duo*), and verified against the Xcode 27.2 (iOS 27.2) SDK headers and SwiftUI/SwiftUICore swiftinterfaces.

## 1. Resizability Foundations

Before tuning iPhone Duo–specific APIs, remove assumptions that break resizing across displays, poses, and Split View:

| Anti-Pattern | Why It Breaks on iPhone Duo | Modern Replacement |
|---|---|---|
| `UIScreen.main.bounds` / `.scale` | Ambiguous with two displays; slated for deprecation | SwiftUI `GeometryProxy` / `@Environment(\.displayScale)`; UIKit `view.bounds`, `traitCollection.displayScale`, or `view.window?.windowScene?.screen` |
| `UIDevice.current.userInterfaceIdiom == .pad` for layout | iPhone Duo's inner display is still `.phone` idiom but regular width! | `@Environment(\.horizontalSizeClass)` / `traitCollection.horizontalSizeClass == .regular` |
| `interfaceOrientation.isLandscape` for layout | Inner display ignores orientation locks and Split View halves can be portrait-shaped in landscape | Size classes (`horizontalSizeClass`, `verticalSizeClass`) or container aspect ratio (`size.width > size.height`) |
| Fixed widths (`frame(width: 390)`) / hardcoded status bar height (`44`, `59`) | Outer display is wider/shorter; status bar moves vertically to the side | Dynamic layout margins, `safeAreaInsets`, `safeAreaLayoutGuide`, flexible frames |
| Symmetric safe area math (`max(insets.left, insets.right)`) | Vertical bar sits on **one** edge (right normally, **left** in left Split View half) | Apply `safeAreaInsets.leading` and `.trailing` (or `.left` and `.right`) **independently** |

### Info.plist Prerequisites (Read-Only Check First)
- **Launch screen**: Must declare `UILaunchScreen`, `UILaunchStoryboardName`, or `INFOPLIST_KEY_UILaunchScreen_Generation` (missing it fails App Store upload with `ITMS-90870` on iOS 27+).
- **`UIRequiresFullScreen`**: Even if present, iPhone Duo resizes when opened/closed and scales on the inner display (including Split View) if locked. Leave it intact until layouts are verified resizable; do not add `UIRequiresFullScreenIgnoredStartingWithVersion` without developer approval.
- **Orientations**: Outer display honors `UISupportedInterfaceOrientations` (add landscape if your app benefits from tent pose); inner display ignores it.

## 2. Asymmetric Safe Areas & Layout Margins

- **Foreground / interactive elements**: stay inside safe areas.
  - SwiftUI places content inside safe areas by default.
  - UIKit: constrain to `view.safeAreaLayoutGuide` or read `view.safeAreaInsets` in `layoutSubviews()` / `safeAreaInsetsDidChange()`.
- **Background / full-bleed artwork**: extend behind toolbars, tab bars, and sidebars.
  - SwiftUI: `.ignoresSafeArea()` on backgrounds only.
  - UIKit: lay out background views to `view.bounds`.
- **Asymmetric layout margins**: UIKit/SwiftUI layout margins on iPhone Duo are also asymmetric (tighter beside the vertical bar/status bar, standard margin on the opposite edge). Constrain to `directionalLayoutMargins` / `layoutMarginsGuide` rather than hardcoded symmetric horizontal padding when aligning foreground content.

```swift
// BAD: assumes symmetric horizontal safe area insets
let horizontalInset = max(view.safeAreaInsets.left, view.safeAreaInsets.right)
contentView.frame = view.bounds.inset(by: UIEdgeInsets(top: 0, left: horizontalInset, bottom: 0, right: horizontalInset))

// GOOD: respects asymmetric safe areas on either edge (outer display & both Split View sides)
contentView.frame = view.bounds.inset(by: view.safeAreaInsets)
```

## 3. Concentric Screen Corners (iOS 26+, Updated for iPhone Duo)

Avoid hardcoded corner radii on full-bleed cards, sheets, or edge-hugging containers. Concentricity APIs automatically match iPhone Duo's outer and inner display curvature:

```swift
// SwiftUI (iOS 26+)
ConcentricRectangle(
    uniformTopCorners: .fixed(20),
    uniformBottomCorners: .concentric(minimum: 12)
)
.fill(.regularMaterial)
```

```swift
// UIKit (iOS 26+)
cardView.cornerConfiguration = .corners(radius: .containerConcentric(minimum: 12))
```

## 4. Adaptive Navigation, Sidebars & Sheet Placement

### Split Views (`NavigationSplitView` / `UISplitViewController`)
Automatically collapse to a single stack on the outer display, expand to tiled/overlay columns on the inner display, and rebalance column widths around the center fold when partially folded.

### Opting In to a Sidebar on the Inner Display (Tab-Based Apps)
For information-dense apps (like Health), convert tabs to a sidebar on the regular-width inner display.

> **Critical API distinction:** On iPadOS (where tabs morph between top tab bar and sidebar), SwiftUI uses `.defaultAdaptableTabBarPlacement(.sidebar)`. On **iPhone / iPhone Duo** (where only one representation is shown at a time), use **`.defaultTabBarPlacement(.sidebar)`** (iOS 27.0+) — `defaultAdaptableTabBarPlacement` is ignored on iPhone!

```swift
// SwiftUI (iOS 27.0+)
TabView(selection: $selection) {
    Tab("Summary", systemImage: "heart", value: Section.summary) { SummaryView() }
    Tab("Browse", systemImage: "square.grid.2x2", value: Section.browse) { BrowseView() }
}
.tabViewStyle(.sidebarAdaptable)
.modifier(DuoSidebarPlacementModifier())

private struct DuoSidebarPlacementModifier: ViewModifier {
    func body(content: Content) -> some View {
        if #available(iOS 27.0, *) {
            content.defaultTabBarPlacement(.sidebar)
        } else {
            content
        }
    }
}
```

```swift
// UIKit (iOS 27.0+)
tabBarController.mode = .tabSidebar
if #available(iOS 27.0, *) {
    tabBarController.sidebar.preferredPlacement = .sidebar
}
```

### Sheet Placement on the Inner Display (iOS 27.0+)
Control whether an inner-display sheet sits centered (horizontal toolbar), leading (horizontal toolbar), or trailing (gets vertical bar):

```swift
// SwiftUI (iOS 27.0+)
.sheet(isPresented: $showInspectorSheet) {
    InspectorSheetView()
        .presentationPlacement(.trailing) // .automatic, .center, .leading, .trailing
}

// UIKit (iOS 27.0+)
if #available(iOS 27.0, *), let sheet = vc.sheetPresentationController {
    // Note: preferredPlacement is ignored when sheet.sourceView != nil
    sheet.preferredPlacement = .trailing
}
```

## 5. Arrangement Views (iOS 27.1+)

`ArrangementView` (SwiftUI) and `UIArrangementViewController` (UIKit) organize a **primary** and **secondary** view dynamically based on size, orientation, and reserved regions (including the center fold!).

- **Split style** (`.split` / `UISplitArrangement`): splits horizontally when wider than tall, vertically when taller than wide, and divides cleanly across the hinge when folded. Ideal for converting paired `HStack`/`VStack` layouts (e.g., player + lyrics, chart + feed).
- **Overlay style** (`.overlay` / `UIOverlayArrangement`): layers primary over secondary in z-order when flat; transitions to side-by-side (or top/bottom in tabletop mode) when partially folded. Ideal for converting `ZStack` layouts like video + playback controls.
- **Architecture rule:** Keep navigation containers (`NavigationSplitView`, `TabView`, `NavigationStack`) **outside** arrangement views — arrangement views handle content layout, not navigation.

```swift
// SwiftUI — Split Arrangement (iOS 27.1+)
if #available(iOS 27.1, *) {
    ArrangementView {
        ArtworkPlayerView()
            .splitArrangementLayoutRatio(0.5)
    } secondary: {
        LyricsListView()
    }
    .arrangementViewStyle(.split) // or .split.axes(.horizontal)
}

// SwiftUI — Overlay Arrangement for media + tabletop controls (iOS 27.1+)
if #available(iOS 27.1, *) {
    ArrangementView {
        PlaybackControlsOverlay()
            .overlayArrangementEdge(.trailing)
    } secondary: {
        VideoCanvasView()
    }
    .arrangementViewStyle(.overlay)
}
```

```swift
// UIKit — Split or Overlay Arrangement (iOS 27.1+)
if #available(iOS 27.1, *) {
    let arrangementVC = UIArrangementViewController()
    arrangementVC.setViewController(controlsVC, for: .primary, animated: false)
    arrangementVC.setViewController(videoVC, for: .secondary, animated: false)
    let arrangement = UIOverlayArrangement() // or UISplitArrangement()
    arrangementVC.updateArrangement(arrangement, animated: false)
}
```

## 6. Reserved Regions (iOS 27.1+)

Use `ReservedRegion` when building custom edge-to-edge UI, custom bars, or custom fold-aware layouts that standard components don't cover.

### Categories (`Kind`)
- **`.occlusion`**: Areas covered by hardware or system UI — outer front-facing camera / Dynamic Island, active inner under-display camera, iPad window controls.
- **`.division`**: Areas where content should divide into separate regions — the center **fold hinge** when iPhone Duo is partially folded.

### Properties of Each `ReservedRegion`
- `frame: CGRect` — rectangle in the view's coordinate space, **including** margins.
- `margins: EdgeInsets` / `UIEdgeInsets` — margins included around the hardware rect for interactive content.
- `isActive: Bool` — whether the region is currently active (e.g., inner camera is active, or hinge is folded).
- `id` — stable region identifier.
- Query options: pass `.includeInactive` to also receive inactive intersecting regions; omit (default `[]`) for active regions only.

### RTL Mirroring Nuance in SwiftUI
Hardware regions (camera, hinge) are fixed in physical space and do not flip in RTL. By default, SwiftUI's `proxy.reservedRegions(kind:options:layoutDirectionBehavior:)` uses `.mirrors`, automatically mirroring the returned frames so custom `Layout` implementations (which SwiftUI also flips) can intersect frames directly without RTL math. Pass `layoutDirectionBehavior: .fixed` only when you perform manual hardware-coordinate positioning.

```swift
// SwiftUI (iOS 27.1+)
GeometryReader { proxy in
    let activeFolds = proxy.reservedRegions(kind: .division)
    let occlusions = proxy.reservedRegions(kind: .occlusion)
    FoldAwareCustomLayout(folds: activeFolds, occlusions: occlusions) {
        ForEach(controls) { control in
            ControlButton(control)
        }
    }
}
```

```swift
// UIKit (iOS 27.1+)
override func layoutSubviews() {
    super.layoutSubviews()
    if #available(iOS 27.1, *) {
        let divisionRegions = reservedRegions(kind: .division)
        let occlusionRegions = reservedRegions(kind: .occlusion)
        // Reposition interactive subviews out of any active region.frame
        layoutInteractiveControls(avoiding: divisionRegions + occlusionRegions)
    }
}
```

## 7. Camera Capture Accessory on the Outer Display (iOS 27.1+)

When your app has an active camera capture session on the inner display, you can project subject-facing content (teleprompter script, countdown, framing preview) onto the outer display using `UISceneAccessory.cameraCapture(sceneConfiguration:)`:

```swift
// UIKit (iOS 27.1+)
if #available(iOS 27.1, *) {
    let config = UISceneConfiguration(name: "SubjectPrompt", sessionRole: .windowApplication)
    config.delegateClass = SubjectPromptSceneDelegate.self
    let accessory = UISceneAccessory.cameraCapture(sceneConfiguration: config)
    accessoryRegistration = registerSceneAccessory(accessory)
}
// Unregister via unregisterSceneAccessory(registration) when capture ends.
```

- **SwiftUI**: `.sceneAccessory { ... }` (iOS 27.0+ container modifier).
- **Rules**: Never pass display/camera/session references (the system binds the active capture session automatically); keep outer touch interaction minimal (e.g., tap-to-focus); never place required controls exclusively on the outer accessory because the system can withdraw it at any time.
