# Accessibility reference

A chart that VoiceOver can't read is unfinished — Apple's HIG calls this out
explicitly: charts, like all infographics, must be fully accessible. Swift Charts
gives you a lot for free (a default accessibility element per mark, and a default
Audio Graph), but the default labels are often just raw values with no context.
Your job is to add the context.

## Table of contents
- [What you get for free](#what-you-get-for-free)
- [Per-mark labels and values](#per-mark-labels-and-values)
- [When to label each mark vs. groups](#when-to-label-each-mark-vs-groups)
- [Writing good chart accessibility labels](#writing-good-chart-accessibility-labels)
- [Hiding redundant axis labels](#hiding-redundant-axis-labels)
- [Audio Graphs / chart descriptor](#audio-graphs--chart-descriptor)

## What you get for free
- Each mark (or group of marks) becomes an accessibility element describing its
  value.
- A default Audio Graphs implementation, which VoiceOver can play as tones that
  trace the data's shape.

This is a floor, not a ceiling. "47" with no context isn't useful; "June 6, voice
tone index 47, settled" is.

## Per-mark labels and values
`ChartContent` has `accessibilityLabel(_:)` and `accessibilityValue(_:)`. Put the
*context* (date, category) in the label and the *reading* in the value:

```swift
ForEach(entries) { e in
    LineMark(x: .value("Day", e.date, unit: .day), y: .value("Index", e.index))
        .accessibilityLabel(e.date.formatted(.dateTime.weekday(.wide).month().day()))
        .accessibilityValue("\(e.index), \(e.band.label)")
}
```

For decorative marks that would add VoiceOver noise (a baseline rule, a halo behind
a marker), hide them: `.accessibilityHidden(true)`.

## When to label each mark vs. groups
This is a judgment call the HIG addresses directly:
- **Label each mark** when individual values are the point — e.g. a Health steps
  chart where people want each day's count.
- **Label groups/spans** when the *shape* is the point and per-point labels would
  be tedious — e.g. Maps' elevation profile summarizes segments of a route rather
  than every meter.
- **A single summary label** is right for a small chart used as a glanceable
  button or preview.

Match the granularity to the chart's purpose, not to "more is better."

## Writing good chart accessibility labels
From Apple's *Enhancing the accessibility of a chart*:
- **Give context, not bare numbers.** Pair a value with its date/category.
- **Avoid subjective words** ("rapidly", "almost") — use actual values so people
  form their own interpretation.
- **Avoid ambiguous formats/abbreviations.** "June 6" beats "6/6"; "60 minutes"
  beats "60m".
- **Describe what the data represents, not what it looks like.** Don't say "the red
  line" — say which series it is.
- **Be consistent about axis order** across your app (always mention X first, say).

## Hiding redundant axis labels
Visible axis/tick labels help sighted users estimate values, but VoiceOver users
get values from mark labels and Audio Graphs, so the visible axis text is usually
redundant noise for them. Hiding it from assistive tech (while keeping it visible)
tightens the experience.

## Audio Graphs / chart descriptor
To go beyond the default, supply a chart title and summary, or a full descriptor,
via `accessibilityChartDescriptor(_:)` with an `AXChartDescriptorRepresentable`:

```swift
SomeChartView()
    .accessibilityChartDescriptor(TrendChartDescriptor(entries: entries))

struct TrendChartDescriptor: AXChartDescriptorRepresentable {
    let entries: [DailyEntry]
    func makeChartDescriptor() -> AXChartDescriptor {
        // Build AXNumericDataAxisDescriptor for X (dates) and Y (0...100),
        // an AXDataSeriesDescriptor of the points, plus a title and a
        // plain-language summary of the key takeaway.
    }
    func updateChartDescriptor(_ descriptor: AXChartDescriptor) { }
}
```

A descriptor lets you provide a high-level spoken summary ("Voice tone index over
30 days, trending down from 62 to 47") that the raw per-mark labels can't, and
powers a richer Audio Graph. Build the `AXChartDescriptor` from the
`AXNumericDataAxisDescriptor` / `AXDataSeriesDescriptor` building blocks (search
the Accessibility docs for the exact initializers when you implement it).
