# Design recipes — making a chart look designed

This is the file to open when the goal is "make it look good," not just "make it
work." Each recipe is a self-contained move with the *why* first, then adaptable
code. They compose — a polished trend chart is usually gradient line + area echo +
quiet axes + one marker + card chrome, layered in that order.

The unifying idea, worth keeping in mind through all of them: **the data is the
hero, everything else is quiet context.** A chart reads as "default" when chrome
(a full grid, a legend, a dot on every point) competes with the data. Reach for
*subtraction* before addition.

> Use the project's design tokens wherever these snippets say `Color.accentColor`,
> `.secondary`, etc. Pulling color/spacing/radius from the same system as the rest
> of the app is the single biggest factor in a chart looking native instead of
> bolted on — and it gives you correct dark mode for free.

## Table of contents
1. [Gradient-by-value line](#1-gradient-by-value-line)
2. [Area echo under the line](#2-area-echo-under-the-line)
3. [Quiet the axes](#3-quiet-the-axes)
4. [One emphasized marker with a halo](#4-one-emphasized-marker-with-a-halo)
5. [Card chrome](#5-card-chrome)
6. [SF Symbol axis](#6-sf-symbol-axis)
7. [Gradient rounded bars](#7-gradient-rounded-bars)
8. [Baseline / threshold reference](#8-baseline--threshold-reference)
9. [Motion](#9-motion)
10. [Putting it together](#10-putting-it-together)

## 1. Gradient-by-value line
**Why:** a flat single-color line states "here is a line." A line whose color
tracks its height states "here is the value" — cool when low, warm when high — the
way the Weather app's temperature line reads. The trick: a vertical
`LinearGradient` is mapped onto the mark's bounding box, so color maps to vertical
position, which maps to value. No per-segment work.

```swift
// Define once; reuse for line and area so they share the color story.
private var valueGradient: LinearGradient {
    .linearGradient(
        colors: [Color.green, Color.accentColor, Color.orange], // low → mid → high
        startPoint: .bottom, endPoint: .top
    )
}

LineMark(x: .value("Day", e.date, unit: .day), y: .value("Index", e.index))
    .interpolationMethod(.monotone)
    .foregroundStyle(valueGradient)
    .lineStyle(StrokeStyle(lineWidth: 2.5, lineCap: .round, lineJoin: .round))
```

Pin the Y domain (`.chartYScale(domain: 0...100)`) so the gradient's color mapping
stays stable as data changes.

## 2. Area echo under the line
**Why:** a soft fill gives the line weight and a sense of volume without shouting.
Echo the line's gradient but fade it to transparent at the bottom, so it reads as
a wash, not a block. Draw it *before* the line (marks render back-to-front).

```swift
AreaMark(x: .value("Day", e.date, unit: .day), y: .value("Index", e.index))
    .interpolationMethod(.monotone)
    .foregroundStyle(.linearGradient(
        colors: [Color.orange.opacity(0.22),   // warm at top, echoing the high end
                 Color.accentColor.opacity(0.10),
                 Color.green.opacity(0)],       // fades out at the bottom
        startPoint: .top, endPoint: .bottom))
```

For a plain single-hue chart, use `[accent.opacity(0.25), accent.opacity(0)]`.

## 3. Quiet the axes
**Why:** the default grid is a fence that fights the data. Strip the X gridlines,
keep a few faint Y reference lines, move labels to a secondary color, put the Y
axis on the leading edge. (Full axis reference: `axes-and-scales.md`.)

```swift
.chartXAxis {
    AxisMarks(values: .stride(by: .day, count: 4)) {
        AxisValueLabel(format: .dateTime.month(.abbreviated).day())
            .font(.caption2).foregroundStyle(.tertiary)
    }
}
.chartYAxis {
    AxisMarks(position: .leading, values: [0, 50, 100]) {
        AxisGridLine().foregroundStyle(.secondary.opacity(0.25))
        AxisValueLabel().font(.caption2).foregroundStyle(.tertiary)
    }
}
```

## 4. One emphasized marker with a halo
**Why:** a dot on every point is visual static. One emphasized point — the latest
reading, "now", or the user's selection — directs the eye. A soft halo (large,
low-opacity) behind a small solid dot reads as a glowing focus point.

```swift
if let latest = store.latest {
    PointMark(x: .value("Day", latest.date, unit: .day), y: .value("Index", latest.index))
        .symbolSize(260)
        .foregroundStyle(latest.tint.opacity(0.18))   // halo
    PointMark(x: .value("Day", latest.date, unit: .day), y: .value("Index", latest.index))
        .symbolSize(80)
        .foregroundStyle(latest.tint)                 // solid core
}
```

Pair with the selection rule + callout from `interaction.md` for the tappable
version.

## 5. Card chrome
**Why:** charts live in cards. On a dark background, a hairline translucent border
is what separates "card" from "flat rectangle" — it catches a sliver of light at
the edge the way real materials do.

```swift
chartContent
    .padding(16)
    .background(
        RoundedRectangle(cornerRadius: 20, style: .continuous)
            .fill(Color.cardBackground)                       // a design token
            .stroke(.white.opacity(0.06), lineWidth: 1)        // the hairline
    )
```

Use `style: .continuous` for Apple's squircle corners. On light backgrounds, swap
the border for a very soft shadow (`.shadow(color: .black.opacity(0.06), radius: 8, y: 2)`).

## 6. SF Symbol axis
**Why:** glyphs under the X axis can carry a second data dimension at a glance —
weather icons under a temperature line, wind-direction chevrons under a wind chart,
mood faces under a journal trend. The axis becomes informative, not just a ruler.

```swift
.chartXAxis {
    AxisMarks(values: .stride(by: .hour, count: 3)) { value in
        AxisValueLabel {
            if let date = value.as(Date.self) {
                Image(systemName: weatherSymbol(for: date))
                    .symbolRenderingMode(.multicolor)
                    .imageScale(.small)
            }
        }
    }
}
```

## 7. Gradient rounded bars
**Why:** flat rectangular bars look like a spreadsheet. A vertical gradient plus
rounded tops gives them a soft, modern feel (the wind-speed bars in marine apps).

```swift
BarMark(x: .value("Hour", h.date, unit: .hour),
        y: .value("Speed", h.speed),
        width: .fixed(6))
    .clipShape(RoundedRectangle(cornerRadius: 3))
    .foregroundStyle(.linearGradient(
        colors: [Color.accentColor.opacity(0.25), Color.accentColor],
        startPoint: .bottom, endPoint: .top))
```

`.cornerRadius(_:)` (the ChartContent modifier) also rounds bars; `clipShape` gives
you more control over which corners.

## 8. Baseline / threshold reference
**Why:** a value means more against a reference — "calm baseline", a goal, an
average. A dashed quiet `RuleMark` with a small annotation gives that anchor
without stealing focus.

```swift
RuleMark(y: .value("Baseline", baseline))
    .foregroundStyle(.secondary.opacity(0.5))
    .lineStyle(StrokeStyle(lineWidth: 1, dash: [4, 4]))
    .annotation(position: .top, alignment: .leading) {
        Text("Calm baseline \(baseline)")
            .font(.caption2).foregroundStyle(.secondary)
    }
```

## 9. Motion
**Why:** when data changes, an instant jump is jarring and easy to miss. A short
animation draws attention to the change and feels alive. (HIG: animate changes,
but don't rely on animation alone — also reflect changes for reduced-motion and
VoiceOver users.)

```swift
Chart { /* marks */ }
    .animation(.smooth(duration: 0.4), value: entries)
```

For a draw-on effect, animate a trim/`opacity` keyed to an `onAppear` flag.

## 10. Putting it together
Order matters — fills behind, line above, marker on top, overlays last:

```swift
Chart {
    if let base = baseline { /* recipe 8: baseline RuleMark */ }

    ForEach(entries) { e in
        // recipe 2: area echo (drawn first = back)
        AreaMark(x: .value("Day", e.date, unit: .day), y: .value("Index", e.index))
            .interpolationMethod(.monotone)
            .foregroundStyle(areaGradient)
        // recipe 1: gradient line
        LineMark(x: .value("Day", e.date, unit: .day), y: .value("Index", e.index))
            .interpolationMethod(.monotone)
            .foregroundStyle(valueGradient)
            .lineStyle(StrokeStyle(lineWidth: 2.5, lineCap: .round, lineJoin: .round))
    }

    // recipe 4: one emphasized marker (drawn last = front)
    if let latest { /* halo + core PointMarks */ }
    // selection rule + callout (interaction.md), if interactive
}
.chartYScale(domain: 0...100)          // stable gradient mapping
// recipe 3: quiet axes
.chartXAxis { /* ... */ }
.chartYAxis { /* ... */ }
.frame(height: 260)
.animation(.smooth, value: entries)    // recipe 9
// recipe 5: wrap the whole thing in card chrome
```

Then **render it** (`RenderPreview`), in light and dark, and adjust what looks off.
Charts are visual; trust the snapshot over the code.
