# Reforge guide format conventions

The canonical reference is `101_understanding_marketplace_liquidity.md` in the project root. When in doubt, mirror what 101 does. This file just catalogs the recurring patterns so you don't have to re-derive them every time.

## File-level

- **Paragraphs are single lines.** The `.html` source has hard line breaks every ~70 characters from the original page rendering. Strip them. A paragraph stays on one line in the output, no matter how long; only insert a newline at a real paragraph boundary. Applies inside callouts as well (each prose line inside a `>` block is one long line, not several `>`-prefixed wrap lines). The user is firm on this — do not let source wrapping leak through.
- **The body starts with `# <Title from toc.md>`** — a single H1 using the title exactly as it appears in `toc.md` (preserve case and punctuation). This is the *only* `#` heading in the file. The rest of the structure stays at `##` / `###` (do not demote).
- **Filename**: `<toc_num>_<lower_snake_case_title>.md` (e.g. `102_defining_a_market_health_metric.md`). Source for the title is `toc.md`, not the title line inside the `.html` (they sometimes drift).
- **End with `## Recap`** and a bulleted list of 2–4 key takeaways. Match the bullet phrasing style of 101 — short, declarative, each starts with a capital letter.

## Structure

```
# <Title from toc.md>

## Overview
<short intro paragraphs>

## What you'll do
1. <step>
2. <step>
3. <step>

## 1. <Section title>
<body>

### <Subsection title>
<body>

>[!example]- <Brand>
>
> <example body>

>[!tip]
>
> <tip body>

## 2. <Section title>
…

## Recap
- <takeaway>
- <takeaway>
```

The `## N.` numbering matches the source's numbered sections. Unnumbered framing sections (`Overview`, `What you'll do`, `Recap`) use `##` without a number.

## "What you'll do" lists

Explicit numbered list — `1.`, `2.`, `3.`, `4.`. (Not the all-`1.` Obsidian-auto-renumber style; the user prefers real numbers.) Bold the key concept words within each item, as 101 does:

```markdown
1. Define **marketplace liquidity**
2. Understand the role of **liquidity** in marketplace growth
3. Understand the role of the **Market Health Metric**
4. Turn **liquidity** and **market health** into concrete targets
```

## Inline emphasis

Source → output:
- `*word*` → `**word**` (bold)
- `/word/` → `_word_` (italic)
- `***word***` → `**_word_**` (bold-italic)
- `****word****` → `**_word_**` (the source occasionally has 4 stars — same meaning)

After conversion, **no `*` should be left as a single-char delimiter** and **no `/` should be left as an italic marker**. Forward slashes in URLs, paths, or "and/or" are fine.

Strip stray `|` separator characters from the source (they were column dividers in the original HTML render).

## Callouts

Two flavors used in this course:

### Example callout

Source pattern:
```
Example

|

<Brand>

<body paragraph(s)>
```

Output:
```markdown
>[!example]- <Brand>
>
> <body paragraph>
>
> <next paragraph>
```

Notes:
- The `-` after `[!example]` makes it collapsible (101 uses this consistently).
- Every line of the body starts with `>` followed by a single space. Blank lines inside the callout are `>` alone.
- If the example contains an image, the image line is also prefixed `>`:  
  `>![](images/<filename>)`
- The body ends when the source moves to the next section header, next "Example", next "Tip", or the screenshot shows the visual block ending.

### Tip callout

Source pattern:
```
Tip

<body, may include bullets>
```

Output:
```markdown
>[!tip]
>
> <body>
>
> - <bullet>
> - <bullet>
```

Same `>` prefix rules.

## Section headings inside numbered sections

The source uses **6-space-indented bold-ish lines** for subsections (e.g. "Pick a side", "Define a unit of intent as your denominator", "Correlation analysis"). Render these as `### Subsection title`.

**Never substitute a heading with bold text.** If something looks structurally like a heading or subheading, it gets `##` or `###`. Bold is for inline emphasis only — not as a poor man's heading. The user is firm on this.

## Images

- Place `![](images/<filename>)` lines at the position the **screenshot** shows the image appearing in. The PNG is the source of truth — don't claim it's too small to read; slice it via `slice_png.py` first (step 0), then read each numbered slice at full resolution.
- **Do not trust `.txt` order as visual order.** `.txt` is just the inventory. Identify each image's *content* by reading the downloaded file (Airbnb funnel? Lyft formula? Shef screenshot? Scatter plot?), then place it next to the paragraph or inside the callout that the content semantically belongs to. Misplaced images (Shef screenshot in a Lyft callout, generic formula stuffed into a brand-specific callout) are the most common error mode here.
- **Nested under a bullet: indent with TWO spaces, never four.** A 4-space indent under a bullet renders as a code block in CommonMark/Obsidian and the image won't display. The continuation must align with the bullet's text column — for `- foo`, that's two spaces past the line start (one space past the dash). The user has been bitten by this: "Не вижу нескольких картинок" — images silently rendered as code instead of showing.

  Correct:
  ```
  - **Organize your data** Some text.

    ![](images/foo.png)
  ```
  Wrong (4 spaces — renders as a code block):
  ```
  - **Organize your data** Some text.

      ![](images/foo.png)
  ```
- **Include every image from `.txt`.** No exceptions. The ~3290×258 wide-thin images aren't decoration — they're breadcrumb banners showing "Define liquidity → Identify driver → Define threshold" with the current section highlighted. They sit right under the corresponding `## N.` header. Identify each image by reading it; never drop one because of its aspect ratio.
- No alt text in the brackets (matches 101: `![](url)`). Don't invent alt text.

## Links

Source: `text <https://example.com/path>` — the `<…>` after the anchor text.

Output: `[text](https://example.com/path)` when the anchor is clear; otherwise paste the raw URL.

## Tone preservation

Don't paraphrase. Don't summarize. Don't "improve" the writing. Don't reorder paragraphs. The job is mechanical cleanup — preserve the author's voice and structure exactly. Curly quotes (`'`, `'`, `"`, `"`) and em-dashes (`—`) in the source: keep them. Don't normalize to ASCII.

## What to skip

- The bare title line at the top of the `.html`.
- Stray `Tip`, `Example`, and `|` marker lines that have been folded into callout syntax.
- Empty repeated `Example` blocks (sometimes the source has a header without content — drop it).
- Footer cruft like navigation links if any leak through.

## Quick visual check against the screenshot

After drafting, eyeball the `.png` and the `.md` side by side:
- Same number of major sections?
- Images in roughly the same vertical positions?
- Callouts in the right places, attributed to the right brand?
- No big paragraph missing?

If yes, ship it.
