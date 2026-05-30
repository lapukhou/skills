---
name: amplitude-chart-to-monitoring
description: Pulls a saved Amplitude chart (retention or funnel) by URL and outputs the per-day values as comma-separated rows, ready to paste into a monitoring spreadsheet. No headers, no labels, no filtering, no commentary — just one row per (variant × metric/step), columns are dates oldest→newest. Use this whenever the user shares an Amplitude chart link and asks for "выгрузи данные", "вставить в таблицу мониторинга", "по дням в строки", "значения через запятую", "into the monitoring sheet", or otherwise wants the raw daily numbers in paste-ready form. Also trigger when the user just drops an `app.amplitude.com/.../chart/...` URL with terse instructions like "выгрузи в таблицу", "достань цифры по дням", or "разверни по дням".
---

# Amplitude chart → monitoring rows

Turn a saved Amplitude chart into rows of comma-separated values that the user pastes straight into existing rows of their monitoring spreadsheet. The input is always one URL.

The user has been explicit about what they want: bare values, no decoration. Anything extra (headers, labels, status notes, analysis) breaks their paste workflow. Resist the urge to be helpful by adding context — the value of this skill is that the output is *exactly* paste-ready.

## Output format

- One row per (segment × metric/step).
- Columns are dates, **oldest first → newest last** (left to right). Amplitude returns days newest-first; you must reverse them.
- Values only, separated by `, ` (comma + space).
- **No headers, no date row, no row labels, no segment names, no commentary, no warnings about incomplete data, no totals column.**
- Wrap the rows in a single fenced code block so the user can copy cleanly.

If the user explicitly asks for headers, a date row, or labels, give them — but the default is bare values only. If the user explicitly asks to exclude certain dates (e.g. "убери май"), drop those columns from every row.

## Workflow

1. **Load the Amplitude tool schema.** `mcp__Amplitude__query_chart` is a deferred tool. Fetch its schema before calling it:
   ```
   ToolSearch(query="select:mcp__Amplitude__query_chart", max_results=1)
   ```

2. **Extract the chart identifier from the URL.**
   - Saved chart: `…/chart/<chartId>` → pass as `chartId`.
   - Chart edit: `…/chart/new/<editId>` or `…/chart/<chartId>/edit/<editId>` → pass as `chartEditId` (preferred when both are present).
   - Dashboard URL with no chart segment → ask the user which chart they meant. Don't guess.

3. **Query the chart.**
   ```
   mcp__Amplitude__query_chart(chartId="<id>")
   ```

4. **Branch on `definition.type`:**
   - `retention` → see "Retention parsing".
   - `funnel` → see "Funnel parsing".
   - anything else → tell the user the chart type isn't supported by this skill and stop. Do not invent a parsing rule for unfamiliar shapes.

5. **Pivot and emit.** One row per (segment × metric/step), values only, comma-separated, oldest date first, inside a single code block. Nothing before or after the code block except a one-line confirmation if needed.

## Retention parsing

Retention charts come back as CSV-shaped rows. Per segment you'll see:
- "Overall / Retained" and "Overall / Retained %" rows — **skip both**, they're totals.
- Per-day rows: `<segment_name>, <date>, <users_d0>, <retained_d0>, <retained_d1>, …`. The first numeric column equals the users at Day 0 (cohort size), then one column per bracket day (D1, D2, D7, …).

For each segment, emit one row per bracket-day in bracket order (D0 first, then D1, D2, …). Bracket-day order matters more than segment order — but Amplitude returns segments in the order they're configured in the chart definition, which is the order to use.

**Example — 2 segments (CG, TG), brackets D0+D1, dates Apr 25 → May 04:**

```
229, 438, 338, 334, 331, 268, 274, 294, 275, 60
31, 46, 58, 50, 48, 37, 32, 25, 1, 0
231, 407, 307, 313, 285, 269, 264, 249, 244, 61
28, 53, 49, 43, 53, 34, 38, 25, 2, 0
```

Row order: segment-1 D0, segment-1 D1, segment-2 D0, segment-2 D1. For more bracket days (D0+D1+D2+D7), keep the same nesting — all of segment 1's rows first (D0, D1, D2, D7), then all of segment 2's.

## Funnel parsing

Funnel charts return per-day per-step values. The CSV columns are typically dates × steps; the exact shape can vary with chart settings. Read the response structure carefully before pivoting — don't assume.

For each segment, emit one row per funnel step in step order (step 1 first). Use the **absolute count** the chart is configured to show (uniques or events) — whichever Amplitude returns is what the user wants. Don't compute conversion rates; don't normalize.

If the funnel response shape isn't obviously one of (a) per-day per-step or (b) per-day per-(segment × step), pause and show the user the raw structure briefly so they can confirm the pivot before you emit final rows.

## What you do NOT do

- Don't filter incomplete days. The most recent day(s) may not have matured (D1 not yet reached, funnel still in flight). Keep them anyway — the user has explicitly said so. They handle this on their end.
- Don't add headers, a date row, segment labels, or analysis.
- Don't add statistical commentary, MDE math, stat-sig checks, or "what I see" summaries unless the user asks in a follow-up.
- Don't normalize, compute percentages, or add a "total" column.
- Don't reorder rows by any logic other than (segment-order × bracket/step-order).
- Don't include the chart URL as a citation in this output. The user already has the URL — they sent it to you.

## Follow-up turns

If the user asks for a transformation in a follow-up turn ("убери май 2", "теперь добавь хедеры с датами", "разверни обратно", "значения через запятую без переносов"), do exactly that to the data you already have. Don't re-query the chart unless the time range or chart could have changed.
