# Vertical Bars, Toolbars & Overflow on iPhone Duo

Synthesized from Apple's *Raise the bar with iPhone Duo*, Human Interface Guidelines (*Designing for iPhone Duo: Vertical controls*), and verified against the Xcode 27.2 (iOS 27.2) SDK headers and SwiftUI swiftinterface.

## 1. Opting In to Vertical Bars

Two requirements — both are mandatory:
1. **Build with the iOS 27.1+ SDK** (Xcode 27.1+). Rebuilding with iOS 27.0 enables app resizing, NOT vertical bars.
2. **Use container-managed bars**:
   - **SwiftUI:** `.toolbar { ... }` attached to views inside `NavigationStack`, `NavigationSplitView`, or `TabView`.
   - **UIKit:** `UINavigationController` (`viewController.navigationItem`, `viewController.setToolbarItems(_:animated:)`) and `UITabBarController`.
   - **Pitfall:** Standalone `UIToolbar`, `UINavigationBar`, or `UITabBar` subviews added manually to a view hierarchy **do not participate** in the vertical bar.

## 2. Shared Bar Region & Container Participation Rules

On iPhone Duo (every pose except inner portrait), navigation controls, toolbar items, and tab bar items coexist in a shared vertical bar (imagine rotating horizontal bars 90° into a vertical stack) alongside the Dynamic Island and redesigned vertical status bar.

| Context | Participates in Vertical Bar? | Behavior |
|---|---|---|
| Single `NavigationStack` / `UINavigationController` + `TabView` / `UITabBarController` | **Yes** | Top bar items sit at top, bottom toolbar items below a vertical spacer, tab bar stays bottom-aligned |
| `NavigationSplitView` / `UISplitViewController` | **Detail column ONLY** | Sidebar & supplementary columns keep horizontal bars above their panes so controls stay near their content |
| Expanded Inspector | **No** | Detail column already owns the vertical bar; avoids competing side bars |
| Sheet on outer display | **Yes** (by default) | Toolbar moves vertically; can opt out with `toolbarVerticalBehavior(.disabled)` / `preferredVerticalBarBehavior = .disabled` |
| Sheet on inner display (centered / `.center` / `.automatic`) | **No** | Remains centered with horizontal bars |
| Sheet on inner display (`.leading` placement) | **No** | Stays horizontal |
| Sheet on inner display (`.trailing` placement) | **Yes** | Receives a vertical bar along the trailing display edge |
| 50/50 Split View multitasking | **Yes (outer edge)** | Left app → **leading/left edge**; Right app → **trailing/right edge** |
| Right-to-Left (RTL) languages | **Yes (hardware-fixed)** | Stays on the **same physical side** of the device (aligned with camera/hardware); content adapts around it |
| Keyboard accessory bar (`inputAccessoryView` / `.keyboard`) | **No** | Stays attached to the keyboard |

## 3. Item Ordering (Top → Bottom)

Audit existing toolbars so items land in the expected top-to-bottom hierarchy on the vertical bar AND remain consistent in horizontal poses:

1. **Primary navigation (top)**: Back or Close button.
   - Automatic Back button in `NavigationStack` / `UINavigationController`.
   - Custom Back/Close: SwiftUI `ToolbarItem(placement: .cancellationAction)` / UIKit leading item with `navigationItem.leftItemsSupplementBackButton = false` (the default).
2. **Prominent actions** (e.g., Done, Confirm):
   - SwiftUI: `ToolbarItem(placement: .topBarPinnedTrailing)` (iOS 27.0+).
   - UIKit: `navigationItem.pinnedTrailingGroup = UIBarButtonItemGroup.fixedGroup(representativeItem: ..., items: [...])` (iOS 16.0+; cannot overflow; assign `representativeItem` if >1 item).
3. **Remaining items**: Keep logical groupings (`ToolbarItemGroup` / `UIBarButtonItemGroup`). The system automatically inserts a vertical spacer between top-bar and bottom-bar placements even inside the unified vertical bar.
4. **Spacers**:
   - Flexible spacers collapse to **zero size** on the vertical axis.
   - Fixed spacers preserve their minimum size.
   - **Rule:** Never insert manual padding/spacing between toolbar items — rely on groups.

## 4. Preparing Toolbar Content & Axis Behavior (iOS 27.1+)

Horizontal bars have **fixed height, flexible width**; vertical bars have **fixed width, flexible height**. Vertical bars therefore strongly favor **symbol-only** items.

### Always Supply Both Symbol and Title
Even when an item renders as an icon in the bar, always provide a title — the overflow menu and expanded forms display **both title and icon**:

```swift
// SwiftUI
ToolbarItem(placement: .topBarTrailing) {
    Button { share() } label: {
        Label("Share", systemImage: "square.and.arrow.up")
    }
}

// UIKit
let shareItem = UIBarButtonItem(
    title: "Share",
    image: UIImage(systemName: "square.and.arrow.up"),
    primaryAction: UIAction { _ in self.share() }
)
```

### Default System Axis Inference
- **Symbol / image items** → move to the vertical bar automatically.
- **Text-only items** (e.g., `Edit`) and **custom views** → stay in the horizontal bar by default.

### Prefer Symbols & Badges Over Inline Text+Icon
Ask: *Does the text reinforce the symbol, or carry standalone data?*
- **Supplementary / count text** (e.g., inbox icon + `"3"`): convert to a symbol-only item with the iOS 26 **badge API** so it participates in the vertical bar:
  - SwiftUI: `Button { ... } label: { Label("Inbox", systemImage: "tray") }.badge(unreadCount)`
  - UIKit: `inboxItem.badge = .count(unreadCount)` (also `.string(...)`, `.indicator()`)
- **Standalone meaningful data** (e.g., cart button showing `"$42.00"` or a wide `UISegmentedControl`): keep on the horizontal axis.

### Controlling Axis Behavior (`axisBehavior`) — iOS 27.1+

Use `ToolbarItemAxisBehavior` (SwiftUI) or `UIBarButtonItem.AxisBehavior` (UIKit):
- `.automatic` — default inference (images → both axes; text & custom views → horizontal).
- `.horizontalOnly` — force horizontal-only. Use for **custom items that transition between text and a symbol** (e.g., custom "Select" ↔ checkmark) so the button never jumps between axes. (Note: SwiftUI's built-in `EditButton` stays horizontal automatically.)
  - *Caution from SDK header:* If an item is `.horizontalOnly` and no horizontal bar is present, it is not shown.
- `.verticalPreferred` — opt a **custom view** (that fits the vertical bar's fixed width or adapts vertically) into the vertical bar.

```swift
// SwiftUI (iOS 27.1+)
.toolbar {
    if #available(iOS 27.1, *) {
        ToolbarItem(placement: .topBarTrailing) {
            SelectToggleButton(isSelecting: $isSelecting)
        }
        .axisBehavior(.horizontalOnly)

        ToolbarItem(placement: .topBarTrailing) {
            CompassToolbarView()
        }
        .axisBehavior(.verticalPreferred)
    } else {
        ToolbarItem(placement: .topBarTrailing) {
            SelectToggleButton(isSelecting: $isSelecting)
        }
    }
}
```

```swift
// UIKit (iOS 27.1+)
if #available(iOS 27.1, *) {
    selectButton.axisBehavior = .horizontalOnly
    compassCustomItem.axisBehavior = .verticalPreferred
}
```

## 5. Adapting Custom Views for Vertical Bars

Read the system's preferred vertical bar edge inside either your content view or a custom toolbar item view. Returns `nil` / `.unspecified` when no vertical bar is used in the current context (e.g., non-Duo iPhone or Duo inner portrait):

```swift
// SwiftUI (iOS 27.1+)
struct CustomActionToolbarView: View {
    @Environment(\.toolbarVerticalEdge) private var toolbarVerticalEdge

    var body: some View {
        let isVertical = toolbarVerticalEdge != nil
        // Hide inline labels and tighten metrics when vertical
        if isVertical {
            VStack(spacing: 6) {
                Image(systemName: "wand.and.stars")
            }
        } else {
            HStack(spacing: 6) {
                Image(systemName: "wand.and.stars")
                Text("Enhance")
            }
        }
    }
}
```

```swift
// UIKit (iOS 27.1+)
final class CustomBarContentView: UIView {
    override init(frame: CGRect) {
        super.init(frame: frame)
        if #available(iOS 27.1, *) {
            registerForTraitChanges(UITraitCollection.systemTraitsAffectingVerticalBarEdge) {
                (self: Self, _) in
                self.updateForVerticalBarEdge(self.traitCollection.verticalBarEdge)
            }
            updateForVerticalBarEdge(traitCollection.verticalBarEdge)
        }
    }

    @available(iOS 27.1, *)
    private func updateForVerticalBarEdge(_ edge: UIVerticalBarEdge) {
        let isVertical = (edge != .unspecified)
        // Adjust subview axis, hide supplementary titles, update intrinsicContentSize
        invalidateIntrinsicContentSize()
    }
}
```

**Legibility check:** Vertical bars have **no scroll edge effect** by default, but gain a solid/opaque background when **Accessibility → Reduce Transparency** is enabled. Test custom views with Reduce Transparency both off and on.

## 6. Managing Overflow, Compression & Visibility Priority

Overflow happens much more frequently on iPhone Duo (outer landscape, keyboard open, pinned PiP in open portrait). Configure three levers:

### Lever 1: Toolbar vs. Tab Bar Compression (iOS 27.1+)
Decide per view whether navigation destinations (tab bar) or screen actions (toolbar) stay visible longer:
- **Navigation-focused views** (e.g., Podcasts — default): toolbar overflows first → `.prefersTabBar` (or `.automatic`).
- **Task-oriented views** (e.g., Games, active editor): tab bar minimizes first to preserve toolbar actions → `.prefersToolbarItems` (SwiftUI) / `.prefersBarItems` (UIKit).

```swift
// SwiftUI (iOS 27.1+)
if #available(iOS 27.1, *) {
    TaskWorkspaceView()
        .toolbarVerticalCompressionBehavior(.prefersToolbarItems)
}

// UIKit (iOS 27.1+)
if #available(iOS 27.1, *) {
    navigationItem.verticalBarCompressionBehavior = .prefersBarItems
}
```

### Lever 2: Consolidate Custom Overflow into the System Overflow Menu
Do not show a second custom `...` button next to the system overflow button. Reserve the `ellipsis` symbol exclusively for system overflow; give other pull-down menus a distinct symbol (e.g., `line.3.horizontal.decrease`, `slider.horizontal.3`).

```swift
// SwiftUI (iOS 27.0+) — inside .toolbar { } OR via view modifier .toolbarOverflowMenu { }
.toolbar {
    if #available(iOS 27.0, *) {
        ToolbarOverflowMenu {
            Button("Export PDF", systemImage: "doc.richtext") { exportPDF() }
            Button("Print", systemImage: "printer") { printDocument() }
        }
    }
}

// UIKit (iOS 16.0+)
navigationItem.additionalOverflowItems = UIDeferredMenuElement.uncached { completion in
    completion([
        UIAction(title: "Export PDF", image: UIImage(systemName: "doc.richtext")) { _ in
            self.exportPDF()
        },
        UIAction(title: "Print", image: UIImage(systemName: "printer")) { _ in
            self.printDocument()
        }
    ])
}
```

### Lever 3: Visibility Priority (iOS 27.0+)
By default, vertical bar items overflow **bottom to top**. Override that by assigning priorities — **prioritize groups first, then individual items inside groups**:
- Keep frequently used actions (Compose, New Note) and status-bearing controls (badged items) at `.high`.
- Put secondary/destructive actions (Archive, Info) at `.low`.
- Use `init(higherThan:)` / `init(lowerThan:)` for fine-grained ordering between built-in tiers.

```swift
// SwiftUI (iOS 27.0+)
.toolbar {
    if #available(iOS 27.0, *) {
        ToolbarItemGroup(placement: .bottomBar) {
            Button("Archive", systemImage: "archivebox") { archive() }
                .visibilityPriority(.low)
            Button("Compose", systemImage: "square.and.pencil") { compose() }
                .visibilityPriority(.high)
        }
        .visibilityPriority(ToolbarItemVisibilityPriority(higherThan: .automatic))
    }
}

// UIKit (iOS 27.0+)
if #available(iOS 27.0, *) {
    composeItem.visibilityPriority = .high
    inboxBadgedItem.visibilityPriority = UIBarButtonItemVisibilityPriority(higherThan: .standard)
    archiveItem.visibilityPriority = .low
}
```

## 7. When (and How) to Opt Out of Vertical Bars (iOS 27.1+)

**Default rule:** Keep vertical bars enabled. Opt out **only** for:
- Single-page, non-scrolling, bottom-heavy layouts where full horizontal width is essential (e.g., Calculator, fullscreen video player with transport controls).
- Control-heavy sheets on the outer display that have only a single bar item (e.g., a lone Close button).

**Stability rule:** Never toggle vertical bar behavior dynamically as a function of transient view state (it triggers a full status-bar axis and safe-area reflow animation). To temporarily hide bars, use `.toolbarVisibility(.hidden, for: ...)` / `setNavigationBarHidden(_:animated:)`.

**Container resolution rules (SwiftUI):**
- `NavigationStack` → resolves from the **top-most view** on the stack.
- `TabView` → resolves from the **selected tab's view**.
- `NavigationSplitView` → resolves from the **trailing-most column**.
- Sheet / modal → resolved by the presentation itself.

```swift
// SwiftUI (iOS 27.1+)
if #available(iOS 27.1, *) {
    CalculatorKeypadView()
        .toolbarVerticalBehavior(.disabled)
}

// UIKit (iOS 27.1+)
final class CalculatorViewController: UIViewController {
    @available(iOS 27.1, *)
    override var preferredVerticalBarBehavior: UIVerticalBarBehavior {
        .disabled
    }
}
// For custom container view controllers, override `childForPreferredVerticalBarBehavior`
// and call `setNeedsUpdateOfVerticalBarConfiguration()` if the active child changes.
```
