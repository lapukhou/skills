---
name: swift-charts
description: >-
  Build and polish data charts in iOS / iPadOS / macOS apps with Apple's native
  Swift Charts framework (`import Charts`) — line, area, bar, point, range,
  scatter, and donut charts, plus the styling that makes them look designed
  rather than default. Use this skill WHENEVER the user wants to add, build,
  implement, style, fix, or beautify a chart, graph, plot, trend line, sparkline,
  bar chart, or data visualization in a SwiftUI (or UIKit-hosted) app — even when
  they don't say "Swift Charts" by name (e.g. "add a trend graph to this screen",
  "make this chart look less generic", "show weekly totals as bars", "the line
  chart needs a gradient and a tappable marker", "plot this time series"). It
  grounds every API call in current Apple documentation via the Xcode MCP and
  verifies the result visually with RenderPreview, so the code compiles against
  the installed SDK and actually looks the way it should. Do NOT use it for web
  charts (Chart.js, D3, Recharts), Python/matplotlib, or third-party iOS chart
  libraries (DGCharts/Charts-iOS, SwiftUICharts) — this is specifically Apple's
  first-party Swift Charts.
---

# Swift Charts

Swift Charts is Apple's declarative charting framework (`import Charts`, iOS 16+).
You compose a chart from *marks* — `LineMark`, `AreaMark`, `BarMark`, `PointMark`,
`RuleMark`, `RectangleMark`, `SectorMark` — inside a `Chart { }` builder, then
shape the result with axis, scale, interaction, and style modifiers.

The framework is easy to get *working* and easy to leave looking generic. The
difference between a default chart and one that looks like it belongs in a
shipping Apple app is a handful of deliberate choices — gradient encoding, axis
restraint, a single emphasized marker, design-token color, card chrome. This
skill covers both halves: correct API, and the polish.

## Operating principle: ground in docs, verify by rendering

Swift Charts evolves every release (selection, scrolling, 3D, function plots, and
vectorized content all arrived in later versions), and a model's memory of the API
drifts. Two MCP tools keep you honest — use them, don't guess:

1. **Before writing any modifier or initializer you're not 100% sure exists in the
   current SDK, search the docs.** `DocumentationSearch(frameworks: ["Charts"], query: "...")`
   returns the real signature. This matters most for the moving parts:
   `chartXSelection`, `chartScrollableAxes` / `chartXVisibleDomain`,
   `chartGesture`, `SectorMark`, `AreaMark` range initializers, axis builders.
   When you cite a signature to the user, it should come from a doc lookup, not
   recall.

2. **After writing the chart, render it.** `RenderPreview` (Xcode MCP) builds the
   `#Preview` and returns a snapshot — read the image back and judge it like a
   designer: is the line readable, are the axes quiet, does the marker land where
   you expect, does it hold up in dark mode (pass
   `previewVariantOverrides: {"Color Scheme": "Dark Appearance"}`)? A chart is a
   visual artifact; verifying it by reading code is like proofreading a photo.
   Render, look, adjust, render again.

If the Xcode MCP isn't connected, fall back to a full `xcodebuild` to confirm it
compiles and tell the user you couldn't verify the look — but prefer the render
loop whenever it's available, because most chart problems are visual, not
syntactic.

## Workflow

1. **Understand the data and the question the chart answers.** What is X, what is
   Y, is X time/category/quantity, how many points, one series or several? The
   data shape picks the mark (see the decision guide). The *question* — "is it
   trending up?", "which category is biggest?", "how does today compare to
   baseline?" — picks what you emphasize.

2. **Find the design system.** Before writing colors and spacing, look for the
   project's tokens — an Asset Catalog of named colors, `Color`/`Font`/spacing
   extensions, a `DesignSystem/` folder, a `DESIGN.md`. Charts that draw from the
   same tokens as the rest of the app look native; charts with hardcoded
   `.blue`/`.red` and magic numbers look bolted on. If tokens exist, use them. If
   they truly don't, pick a small, restrained palette and say so.

3. **Build the smallest correct chart first** — the marks plus a sensible Y
   domain. Get it compiling and rendering before layering polish. A working plain
   chart you can see beats an elaborate one that won't build.

4. **Layer the polish deliberately** (see `references/design-recipes.md`). Each
   move should earn its place by making the data clearer or the view calmer, not
   by adding decoration.

5. **Render and iterate.** Snapshot it, in light and dark. Fix what looks off.
   Repeat until it reads cleanly at a glance.

6. **Make it accessible.** A chart that VoiceOver can't read is unfinished — add
   per-mark `accessibilityLabel`/`accessibilityValue` or a chart descriptor (see
   `references/accessibility.md`).

## Choosing the mark

The mark is a consequence of the data and the question, not a style choice:

| Data / question | Mark | Notes |
|---|---|---|
| Value over continuous time, trend matters | `LineMark` | `+ AreaMark` underneath for volume/emphasis |
| Magnitude across categories, comparison matters | `BarMark` | Vertical for few categories, horizontal for many/long labels |
| Cumulative or "share of total" over time | stacked `AreaMark` / `BarMark` | `stacking: .standard` (default) or `.normalized` for 100% |
| Correlation between two quantities | `PointMark` | A scatter plot; encode a third dimension with color/size |
| A range or band (min–max, hi–lo) per X | range `AreaMark` / `BarMark` / `RuleMark` | The `(x:, yStart:, yEnd:)` initializers |
| A reference line / threshold / baseline | `RuleMark` | Dashed, quiet color, often annotated |
| Highlight a region (now, a selected span) | `RectangleMark` | Low opacity behind the data |
| Parts of a whole, few slices | `SectorMark` | Donut/pie — use sparingly; bars usually compare better |
| Heat map | `RectangleMark` | `xStart/xEnd` × `yStart/yEnd` grid + `foregroundStyle(by:)` |

When unsure between two, prefer the more common type — people read bar and line
charts fastest (Apple HIG, *Designing effective charts*).

## What separates a designed chart from a default one

These are the recurring moves; full code for each is in
`references/design-recipes.md`. The mental model matters more than the snippets:

- **Encode meaning in color, not decoration.** A vertical `LinearGradient` on a
  `LineMark` maps color to height, so the line's hue *is* its value (cool when
  low, warm when high). `foregroundStyle(by:)` colors series/categories from a
  scale. Color that carries data reads as designed; color chosen because it's
  pretty reads as arbitrary.
- **Quiet the axes.** Default axes draw a full grid "fence" that competes with the
  data. Keep the data loudest: drop most grid lines, keep 2–3 reference Y values,
  set labels in a secondary/tertiary color, move the Y axis to `.leading` and
  thin the lines. Compose two `AxisMarks` to show gridlines and labels at
  *different* densities.
- **Emphasize one point, not all of them.** A dot on every data point is noise. A
  single emphasized marker — "now", the latest reading, the user's selection —
  with a soft halo behind a solid dot draws the eye to what matters.
- **Smooth honestly.** `interpolationMethod(.monotone)` gives a soft curve that
  never overshoots the data; `.catmullRom` is curvier but can imply values you
  don't have. Round the line caps (`lineCap: .round`) for a softer feel.
- **Give it chrome.** Wrap the chart in a card: design-token fill, continuous
  corner radius, and on dark backgrounds a hairline translucent border
  (`white.opacity(~0.06)`) — that border is what reads as "card" rather than
  "rectangle".
- **Let SF Symbols do axis duty.** A custom `AxisValueLabel { Image(systemName:) }`
  turns the X axis into a row of weather/mood/direction glyphs that carry data,
  the way the Weather and Fitness apps do.
- **Make it feel alive.** Animate data changes (`.animation(.smooth, value:)`),
  add an interactive selection with a material callout, enable horizontal
  scrolling for long histories instead of cramming everything into one width.

The throughline: **the data is the hero; everything else is quiet context.** When
a chart looks "off," it's usually because some chrome (a grid, a legend, a pile of
dots) is competing with the data for attention. Take things away before adding.

## Reference files

Read the one that matches what you're building — they hold the full signatures
(doc-verified) and worked examples, so you don't reconstruct the API from memory:

- **`references/marks.md`** — every mark type, its initializers (including range
  and stacking variants), `interpolationMethod`, combining marks, multi-series.
- **`references/axes-and-scales.md`** — `chartXAxis`/`chartYAxis` builders,
  composing `AxisMarks`/`AxisGridLine`/`AxisTick`/`AxisValueLabel`, value strides,
  date/number/percent formatting, `chartXScale`/`chartYScale` domains, and the
  style scales (`chartForegroundStyleScale`, `chartSymbolScale`).
- **`references/interaction.md`** — `chartXSelection` for tap/drag selection,
  `chartOverlay` + `ChartProxy` for custom gestures and value-at-point,
  annotations and callouts, and scrolling (`chartScrollableAxes`,
  `chartXVisibleDomain`, `chartScrollPosition`, `chartScrollTargetBehavior`).
- **`references/design-recipes.md`** — copy-adaptable code for every polish move
  above: gradient-by-value line, area echo, quiet axes, now/selection marker with
  halo, card chrome, SF-Symbol axes, gradient rounded bars, motion. **Start here
  when the goal is "make it look good."**
- **`references/accessibility.md`** — per-mark `accessibilityLabel`/`Value`, when
  to label each mark vs. groups, Audio Graphs, and `accessibilityChartDescriptor`.

## Guardrails

- **Verify before you claim.** Don't tell the user a modifier exists or a chart
  looks good unless you've checked the doc or seen the render. "I rendered it and
  the marker overlaps the axis label" is worth more than a confident guess.
- **Respect the host project's conventions.** Match its color tokens, spacing
  scale, font system, and SwiftUI idioms. The chart should look like the same
  hand wrote it.
- **Don't over-build.** If the user asked for a simple sparkline, a gradient
  donut with scroll-zoom and a custom drag gesture is the wrong answer. Scale the
  polish to the ask.
- **Check availability.** Selection, scrolling, `SectorMark`, and 3D charts have
  minimum-OS requirements. If the project's deployment target is older than a
  feature, the doc will say so — gate with `if #available` or choose an
  alternative, and tell the user.
