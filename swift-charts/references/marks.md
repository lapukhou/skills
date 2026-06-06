# Marks reference

A *mark* is one visual representation of data. You add marks inside `Chart { }`,
either by listing them, wrapping data in `ForEach`, or using the
`Chart(data) { element in ... }` initializer that wraps an implicit `ForEach`.
Every mark conforms to `ChartContent`, so the styling modifiers
(`foregroundStyle`, `opacity`, `lineStyle`, `interpolationMethod`, `annotation`,
`cornerRadius`, `shadow`, `accessibilityLabel`…) apply to all of them.

Positions are `PlottableValue`s built with `.value("Label", someValue)`. The
"Label" string names the dimension — it shows up in default axes, legends, and
accessibility, so make it meaningful.

## Table of contents
- [LineMark](#linemark)
- [AreaMark](#areamark) — including range areas and stacking
- [BarMark](#barmark) — including ranges and stacking
- [PointMark](#pointmark)
- [RuleMark](#rulemark)
- [RectangleMark](#rectanglemark)
- [SectorMark](#sectormark)
- [Combining marks & multiple series](#combining-marks--multiple-series)
- [Interpolation](#interpolation)
- [Encoding data into mark characteristics](#encoding-data-into-mark-characteristics)

## LineMark
Connects values into a line. The default for a time series where the trend is the
point.

```swift
Chart(entries) { entry in
    LineMark(
        x: .value("Day", entry.date, unit: .day),
        y: .value("Index", entry.index)
    )
}
```

Group into separate lines with the `series:` parameter:

```swift
LineMark(
    x: .value("Month", row.month),
    y: .value("Sales", row.sales),
    series: .value("Region", row.region)
)
.foregroundStyle(by: .value("Region", row.region))
```

Useful modifiers: `.interpolationMethod(.monotone)`, `.lineStyle(StrokeStyle(lineWidth:lineCap:lineJoin:dash:))`,
`.foregroundStyle(_:)` (solid or gradient), `.symbol(...)` / `.symbolSize(...)` to
mark each point.

## AreaMark
A filled region under a line (or between two lines). Use it for volume, emphasis,
or "share of total."

```swift
AreaMark(
    x: .value("Day", entry.date, unit: .day),
    y: .value("Index", entry.index)
)
.interpolationMethod(.monotone)
.foregroundStyle(.linearGradient(
    colors: [.accentColor.opacity(0.25), .accentColor.opacity(0)],
    startPoint: .top, endPoint: .bottom))
```

**Range area** (a band between two Y values per X) — doc-verified initializer
`init(x:yStart:yEnd:)`:

```swift
AreaMark(
    x: .value("Day", d.date),
    yStart: .value("Low", d.low),
    yEnd: .value("High", d.high)
)
.opacity(0.2)
```

**Stacking** — `init(x:y:stacking:)` and `init(x:y:series:stacking:)`. Stacking
methods: `.standard` (default, from zero), `.normalized` (100%), `.center`
(streamgraph), `.unstacked`. For multiple stacked regions, give each its `series:`.

## BarMark
Magnitude across categories, or a value per time bucket.

```swift
Chart(data) {
    BarMark(
        x: .value("Department", $0.department),
        y: .value("Profit", $0.profit)
    )
}
```

Key initializers (doc-verified):
- `init(x:y:width:height:stacking:)` — standard vertical/horizontal bar.
- `init(x:yStart:yEnd:width:)` — bar spanning a Y interval (floating bars,
  candlesticks, ranges).
- `init(xStart:xEnd:y:height:)` — horizontal interval bar.
- A time bucket is just an X range: `x: .value("Time", $0.date ..< $0.date.advanced(by: 1800))`.

`width`/`height` take a `MarkDimension`: `.automatic`, `.fixed(8)`,
`.ratio(0.6)`, `.inset(2)`. Round corners with `.cornerRadius(_:)` (a
`ChartContent` modifier) or by clipping to a `RoundedRectangle`. Stacking works
exactly like AreaMark.

## PointMark
A scatter plot, or emphasized points on a line. Encode extra dimensions with
`foregroundStyle(by:)`, `symbol(by:)`, `symbolSize(by:)`.

```swift
PointMark(
    x: .value("Width", $0.width),
    y: .value("Height", $0.height)
)
.symbolSize(80)
.foregroundStyle(by: .value("Category", $0.category))
```

For a "now"/selected dot, layer two PointMarks at one location — a large
low-opacity halo behind a small solid dot (see `design-recipes.md`).

## RuleMark
A single horizontal or vertical reference line. Perfect for baselines,
thresholds, averages, or marking a selected X.

```swift
// Horizontal threshold across the whole plot:
RuleMark(y: .value("Baseline", baseline))
    .foregroundStyle(.secondary.opacity(0.5))
    .lineStyle(StrokeStyle(lineWidth: 1, dash: [4, 4]))
    .annotation(position: .top, alignment: .leading) {
        Text("Baseline \(baseline)").font(.caption2).foregroundStyle(.secondary)
    }

// Vertical rule at a selected date:
RuleMark(x: .value("Selected", selectedDate, unit: .day))
    .foregroundStyle(.tertiary)
```

Also supports interval rules: `init(x:yStart:yEnd:)`, `init(xStart:xEnd:y:)` —
e.g. error bars or hi-lo sticks.

## RectangleMark
Maps data to filled rectangles. Two main uses: **annotate a region** (a "now"
band, a selected span — low opacity behind the data) and **heat maps** (a grid of
`xStart/xEnd` × `yStart/yEnd` rectangles colored by value).

```swift
// Shade the "past" region up to now:
RectangleMark(
    xStart: .value("Start", firstDate),
    xEnd: .value("Now", Date.now),
    yStart: nil, yEnd: nil
)
.foregroundStyle(.white.opacity(0.04))
```

Many initializers exist (point+interval, interval+interval, fixed CGFloat edges);
search the docs for the exact shape you need.

## SectorMark
Donut and pie charts (iOS 17+). Use sparingly — bars compare magnitudes more
accurately. A donut (`innerRadius > 0`) reads better than a full pie.

```swift
Chart(slices) {
    SectorMark(
        angle: .value("Count", $0.count),
        innerRadius: .ratio(0.6),
        angularInset: 1.5
    )
    .cornerRadius(4)
    .foregroundStyle(by: .value("Category", $0.category))
}
```

Confirm availability against the project's deployment target before using.

## Combining marks & multiple series

List marks together; **draw order is back-to-front**, so put fills before lines
before emphasized points:

```swift
Chart {
    ForEach(entries) { e in
        AreaMark(x: .value("Day", e.date), y: .value("Index", e.index))   // back
        LineMark(x: .value("Day", e.date), y: .value("Index", e.index))   // middle
    }
    RuleMark(y: .value("Goal", goal))                                     // overlay
    if let sel { PointMark(x: .value("Day", sel.date), y: .value("Index", sel.index)) } // front
}
```

Multiple series: either use the `series:` parameter (LineMark/AreaMark) or one
`ForEach` per series. Distinguish series with `foregroundStyle(by:)` and define
the colors with `chartForegroundStyleScale` (see `axes-and-scales.md`).

## Interpolation
`.interpolationMethod(_:)` on line/area marks:
- `.linear` — straight segments (default); honest, can look jagged.
- `.monotone` — smooth, **never overshoots** the data. Best default for trends.
- `.catmullRom` — smoother/curvier, but can bow past real values.
- `.cardinal`, `.stepStart`/`.stepCenter`/`.stepEnd` — steps for discrete state.

## Encoding data into mark characteristics
Instead of styling every mark by hand, bind a data field to a visual channel and
let a scale map it:
- `foregroundStyle(by: .value("Category", x))` → color per category
- `lineStyle(by:)` → dash pattern per category
- `symbol(by:)` / `symbolSize(by:)` → shape/size per category
- `position(by:)` → side-by-side grouping (e.g. grouped bars)

The mapping is controlled by the matching scale modifier
(`chartForegroundStyleScale`, `chartSymbolScale`, `chartLineStyleScale`,
`chartSymbolSizeScale`) and surfaced in the legend.
