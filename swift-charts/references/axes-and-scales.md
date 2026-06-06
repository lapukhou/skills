# Axes & scales reference

Axes are where most of the "this looks default" problem lives. Swift Charts
auto-generates a full grid by default; designed charts take control of it. Scales
control the data→position and data→style mapping.

## Table of contents
- [The axis builder model](#the-axis-builder-model)
- [Choosing which values appear](#choosing-which-values-appear)
- [Formatting axis labels](#formatting-axis-labels)
- [Styling axis components](#styling-axis-components)
- [Composing two AxisMarks (grid ≠ labels)](#composing-two-axismarks-grid--labels)
- [Custom label content (SF Symbols, multi-line)](#custom-label-content-sf-symbols-multi-line)
- [Position scales — chartXScale / chartYScale](#position-scales--chartxscale--chartyscale)
- [Style scales — color, symbol, line, size](#style-scales--color-symbol-line-size)
- [Axis labels & plot sizing](#axis-labels--plot-sizing)

## The axis builder model
`.chartXAxis { }` and `.chartYAxis { }` take an `@AxisContentBuilder` closure. You
add one or more `AxisMarks`, and inside each you compose the components you want —
`AxisGridLine`, `AxisTick`, `AxisValueLabel`. **Omit a component to omit it from
the axis.** This is the key: to remove gridlines, just don't add `AxisGridLine`.

```swift
.chartXAxis {
    AxisMarks {                 // default values
        AxisValueLabel()        // labels only — no gridline, no tick
    }
}
```

## Choosing which values appear
Pass `values:` to control placement:
- `.automatic` (default) — framework decides.
- `.stride(by: .day, count: 4)` — every 4th day (Date axes; `.hour`, `.month`…).
- `.stride(by: 25)` — every 25 units (numeric).
- An explicit array: `values: [0, 50, 100]` — exactly these.

```swift
.chartXAxis {
    AxisMarks(values: .stride(by: .day, count: 4)) {
        AxisValueLabel(format: .dateTime.month(.abbreviated).day())
    }
}
```

## Formatting axis labels
Give `AxisValueLabel` (or the `AxisMarks(format:)` shorthand) a `FormatStyle`:
- Dates: `.dateTime.month(.abbreviated).day()`, `.dateTime.hour()`, `.dateTime.weekday(.narrow)`
- Percent: `Decimal.FormatStyle.Percent.percent.scale(1)` (scale 1 → values are already 0–100)
- Numbers: `.number.precision(.fractionLength(0))`, `.number.notation(.compactName)` (1.2K)
- Currency: `.currency(code: "USD")`

## Styling axis components
Every axis component takes a stroke and accepts the `AxisMark` styling methods
(`.font(_:)`, `.foregroundStyle(_:)`):

```swift
AxisGridLine().foregroundStyle(.secondary.opacity(0.3))
AxisGridLine(stroke: StrokeStyle(lineWidth: 0.5, dash: [2, 4]))
AxisTick(stroke: StrokeStyle(lineWidth: 0.5))
AxisValueLabel().font(.caption2).foregroundStyle(.tertiary)
```

Quiet-axis defaults that read well: labels in `.tertiary`/`.secondary`, gridlines
at `opacity(~0.3)` or removed, Y axis moved to `.leading` so labels don't push the
plot's leading edge inward.

## Composing two AxisMarks (grid ≠ labels)
A signature designed-chart move: show gridlines at one density and labels at a
sparser one, so the grid gives subtle structure without label clutter. This is the
exact pattern from Apple's *Customizing axes in Swift Charts*:

```swift
.chartYAxis {
    AxisMarks(values: [0, 50, 100]) {        // labels only at 0/50/100
        AxisValueLabel()
    }
    AxisMarks(values: [0, 25, 50, 75, 100]) { // faint gridlines at every 25
        AxisGridLine().foregroundStyle(.secondary.opacity(0.25))
    }
}
```

## Custom label content (SF Symbols, multi-line)
`AxisValueLabel { ... }` takes arbitrary view content. Use `value.as(Date.self)`
to recover the value and branch on it. Put an SF Symbol on the X axis to make it
carry data (weather, mood, wind direction):

```swift
.chartXAxis {
    AxisMarks(values: .stride(by: .hour, count: 3)) { value in
        AxisValueLabel {
            if let date = value.as(Date.self) {
                Image(systemName: icon(for: date))      // your data→symbol map
                    .imageScale(.small)
                    .foregroundStyle(tint(for: date))
            }
        }
    }
}
```

Multi-line labels (e.g. show the date only under the first tick) — branch on
`value.index == 0` inside a `VStack`, as Apple's battery-level example does.

## Position scales — chartXScale / chartYScale
Control the visible domain (range of data shown) and padding:

```swift
.chartYScale(domain: 0...100)                 // pin the Y range
.chartXScale(domain: startDate...endDate)
.chartYScale(domain: 0...maxValue, range: .plotDimension(startPadding: 8, endPadding: 8))
```

Pinning the Y domain is often a *design* decision: a fixed `0...100` keeps the
chart stable as data changes and prevents a flat trend from looking dramatic
because the framework auto-zoomed the axis.

For categorical axes the domain is an array: `.chartXScale(domain: ["Mon","Tue",...])`
also fixes the order.

## Style scales — color, symbol, line, size
When you encode data with `foregroundStyle(by:)` / `symbol(by:)` / `lineStyle(by:)`
/ `symbolSize(by:)`, the matching scale defines the actual visual values and the
legend:

```swift
.chartForegroundStyleScale([
    "Calm": Color.green,
    "Settled": Color.accentColor,
    "Elevated": Color.orange,
])
// or a closure form:
.chartForegroundStyleScale(domain: categories) { cat in colorFor(cat) }

.chartSymbolScale(domain: ["A", "B"], range: [.circle, .square])
.chartLineStyleScale(["Actual": StrokeStyle(lineWidth: 2),
                      "Forecast": StrokeStyle(lineWidth: 2, dash: [4])])
```

If you've removed all `by:` encodings (e.g. a single-series line with a gradient),
remove the now-unused `chartForegroundStyleScale` too — a dangling scale is dead
code that can also resurrect an unwanted legend.

## Axis labels & plot sizing
- Axis titles: `.chartXAxisLabel("Date", position: .bottom)`,
  `.chartYAxisLabel("kg", position: .leading)`.
- Hide an axis entirely: `.chartXAxis(.hidden)`.
- Hide the legend: `.chartLegend(.hidden)`; reposition: `.chartLegend(position: .bottom)`.
- Plot size/aspect: `.chartPlotStyle { $0.frame(height: 220) }`.
- Set the overall chart frame with a normal `.frame(height:)` on the `Chart`.
