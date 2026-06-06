# Interaction & scrolling reference

Interaction turns a static chart into something people explore. The two pillars
are **selection** (tap/drag to inspect a value) and **scrolling** (pan a long
time series through a fixed window). Both have minimum-OS requirements — confirm
against the project's deployment target.

## Table of contents
- [Selection with chartXSelection (the easy path)](#selection-with-chartxselection-the-easy-path)
- [Drawing the selection: rule + callout](#drawing-the-selection-rule--callout)
- [Custom gestures with chartOverlay + ChartProxy](#custom-gestures-with-chartoverlay--chartproxy)
- [Annotations](#annotations)
- [Scrolling a long series](#scrolling-a-long-series)
- [Expanding the hit target](#expanding-the-hit-target)

## Selection with chartXSelection (the easy path)
`chartXSelection(value:)` (iOS 17+) binds the selected X value to a `@State`. The
framework handles the tap/drag/scrub gesture and snaps to the nearest value — far
less code than a manual gesture.

```swift
@State private var selectedDate: Date?

Chart(entries) { e in
    LineMark(x: .value("Day", e.date, unit: .day), y: .value("Index", e.index))
}
.chartXSelection(value: $selectedDate)
```

The binding gives you the X; look up the matching datum yourself:

```swift
var selectedEntry: DailyEntry? {
    guard let selectedDate else { return nil }
    return entries.min(by: {
        abs($0.date.timeIntervalSince(selectedDate)) < abs($1.date.timeIntervalSince(selectedDate))
    })
}
```

There is also `chartYSelection(value:)` and range variants
(`chartXSelection(range:)`) for selecting a span.

## Drawing the selection: rule + callout
Once you have the selected datum, draw a `RuleMark` at its X and hang a callout
off it with `.annotation`. Use `overflowResolution` so the callout stays inside
the plot near the edges, and a material background so it floats above the chart:

```swift
if let sel = selectedEntry {
    RuleMark(x: .value("Selected", sel.date, unit: .day))
        .foregroundStyle(.tertiary)
        .annotation(
            position: .top,
            overflowResolution: .init(x: .fit(to: .chart), y: .disabled)
        ) {
            VStack(alignment: .leading, spacing: 2) {
                Text(sel.date, format: .dateTime.weekday(.wide).month().day())
                    .font(.caption2).foregroundStyle(.secondary)
                Text("\(sel.index)").font(.headline)
            }
            .padding(8)
            .background(.thinMaterial, in: RoundedRectangle(cornerRadius: 8, style: .continuous))
        }
}
```

## Custom gestures with chartOverlay + ChartProxy
When you need behavior `chartXSelection` doesn't give (a continuous drag readout,
both X and Y, custom snapping), drop to `chartOverlay`. The `ChartProxy` converts
between screen points and data values:

```swift
.chartOverlay { proxy in
    GeometryReader { geo in
        Rectangle().fill(.clear).contentShape(Rectangle())
            .gesture(
                DragGesture(minimumDistance: 0)
                    .onChanged { g in
                        let origin = geo[proxy.plotAreaFrame].origin
                        let x = g.location.x - origin.x
                        if let date: Date = proxy.value(atX: x) {
                            selectedDate = date
                        }
                    }
                    .onEnded { _ in /* keep or clear selection */ }
            )
    }
}
```

`ChartProxy` essentials:
- `value(atX:as:)` / `value(atY:as:)` / `value(at:as:)` — point → data value(s).
- `position(forX:)` / `position(forY:)` — data value → point (for placing overlays).
- `plotAreaFrame` / `plotFrame` — the plot rect (resolve via the `GeometryProxy`).
- `foregroundStyle(for:)`, `symbol(for:)` — recover a scale's output for a value.

`chartBackground` is the same idea but draws *behind* the marks.

## Annotations
`.annotation(position:alignment:spacing:overflowResolution:content:)` attaches a
view to a mark, positioned relative to its bounds. Positions: `.top`, `.bottom`,
`.leading`, `.trailing`, `.overlay`, `.topLeading`, etc. Use it for value labels
on bars, a callout on a selected point, or a label on a baseline `RuleMark`. The
`overflowResolution` parameter keeps annotations from clipping at plot edges.

## Scrolling a long series
For more data than fits a single width, scroll instead of compress:

```swift
Chart(data) { BarMark(x: .value("Day", $0.date, unit: .day), y: .value("Steps", $0.steps)) }
    .chartScrollableAxes(.horizontal)
    .chartXVisibleDomain(length: 3600 * 24 * 30)   // ~30 days visible (seconds for a Date axis)
    .chartScrollPosition(x: $scrollX)              // bind/observe position
    .chartScrollTargetBehavior(
        .valueAligned(matching: DateComponents(hour: 0))   // settle on day boundaries
    )
```

- `chartXVisibleDomain(length:)` — width of the visible window, in **data units**
  (seconds for `Date`, count of categories for categorical).
- `chartScrollPosition(initialX:)` — start position (e.g. scrolled to "now");
  `chartScrollPosition(x: $binding)` — two-way.
- `chartScrollTargetBehavior(.valueAligned(...))` — snap to value boundaries when
  the scroll settles, so it never stops mid-bar.

## Expanding the hit target
Small marks are hard to tap. `chartXSelection` already scrubs the whole plot. With
a manual gesture, put the `contentShape(Rectangle())` over the entire overlay (as
above) so the user can drag anywhere, not just exactly on the line — this is the
HIG recommendation for comfortable, accessible interaction.
