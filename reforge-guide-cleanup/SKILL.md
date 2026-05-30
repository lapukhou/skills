---
name: reforge-guide-cleanup
description: Cleans up Reforge Marketplace Growth course guides — converts a folder's dirty plain-text/HTML dump into a properly formatted Obsidian-flavored Markdown file in the project root, downloads referenced images into the project's `images/` directory, and uses the folder's screenshot (.png) or video as a visual reference to verify structure and image placement. Use this skill whenever the user asks to "clean up a guide", "process guide N", "convert this guide to markdown", "process the remaining guides", "make the rest of the course look like 101", or points at a numbered folder (e.g. 114, 115, 348) inside `rfrg-marketplace-growth/` and wants it turned into a polished `.md`. Strongly prefer this skill over ad-hoc text munging whenever the user is working in the rfrg-marketplace-growth project and the inputs match the pattern: `N/N.html` + `N/N.txt` (optional) + `N/N.png` (or video).
---

# Reforge Guide Cleanup

This skill turns a raw Reforge course guide (one folder per guide, containing a dirty plain-text dump, an image-URL list, and a reference screenshot) into a single polished Markdown file in the project root, with all referenced images downloaded into `images/`.

The canonical example of the **output** style is `101_understanding_marketplace_liquidity.md` in the project root. Read it once at the start of each session to anchor on the formatting conventions, since they're easier to internalize from the real artifact than from any description.

## Working with the user

When you need clarification or want to offer a choice while running this skill, ask via the `AskUserQuestion` form (not free-text prompts in the response body), and phrase the questions, options, and labels in **Russian**. The user works in Russian and finds the form faster to answer than a wall of prose. Use a free-text inline question only for a single trivial yes/no follow-up.

## Project layout

```
rfrg-marketplace-growth/         ← project root (the working directory)
├── toc.md                       ← maps toc number ↔ folder number ↔ title
├── 101_understanding_marketplace_liquidity.md   ← canonical output example
├── images/                      ← all downloaded images go here (skill creates if missing)
├── 114/
│   ├── 114.html                 ← dirty plain-text content (filename says .html but it's text)
│   ├── 114.txt                  ← image URLs in the order they appear in the guide
│   └── 114.png                  ← screenshot of the rendered page (visual reference)
├── 115/ ...
└── 122/
    ├── 122.html
    └── 122.png                  ← no .txt → this guide has no images
```

Some folders have a video file (e.g. `.mov`, `.mp4`) instead of (or alongside) a `.png` because the page was too tall for a single screenshot. Treat it the same way: visual reference. Some folders have **no** `.txt` — that means the guide contains no images; don't invent any.

## Pipeline

For each guide the user asks about, run these steps in order. The model does the heavy lifting on conversion; the scripts handle image downloads and PNG slicing.

### 0. Slice the reference PNG FIRST (if one exists)

Before reading anything else, slice `<folder>/<folder>.png` into numbered chunks. The screenshots are huge (often 25,000+ pixels tall) — the Read tool downsamples the whole image to a thumbnail where text is illegible. Slicing keeps each chunk at full resolution.

```bash
python3 ~/.claude/skills/reforge-guide-cleanup/scripts/slice_png.py <folder>
```

This writes `<folder>/slices/01.png`, `02.png`, … `NN.png`, zero-padded so they sort top-to-bottom by name. Skip this step only if the guide's visual reference is a video (`.mov`/`.mp4`) instead of a PNG — in that case, list the file and proceed without slicing.

**Read these slices in order from `01.png` onwards** when you need to understand structure or place images. Don't ever try to read the whole PNG directly — it'll come back as an illegible thumbnail and you'll guess wrong about placement.

### 1. Resolve which guides to process

- If the user names a folder (e.g. "process 114", "clean up the 348 guide"), process just that folder.
- If the user says "all", "the rest", "the remaining guides", or doesn't specify: read `toc.md`, list every folder mentioned there, and skip the ones whose output `.md` already exists in the project root. Process the remainder.
- Always cross-reference `toc.md` to discover the **toc number** (e.g. 102, 201, 301) and the **title** for each folder. The toc number, not the folder number, is the prefix in the output filename. Example: folder `114` → toc shows "102. Defining a market health metric (114)" → output file `102_defining_a_market_health_metric.md`.

### 2. Download the images

Run the helper script from the project root:

```bash
python3 ~/.claude/skills/reforge-guide-cleanup/scripts/download_images.py <folder>
```

Where `<folder>` is e.g. `114` or an absolute path. The script:
- Reads `<folder>/<folder>.txt`
- Downloads each URL into `images/` at the project root (creating the dir if missing)
- Uses the last URL segment as the filename (e.g. `043621aa…-3290x258.png`)
- Skips files that already exist (idempotent — safe to rerun)
- Prints one line per URL with status

If the folder has no `.txt`, the script no-ops with a clear message. Don't hand-roll `curl` — the script keeps filenames consistent with what the `.md` will reference.

You can also pass `--all` to download images for every folder mentioned in `toc.md`:

```bash
python3 ~/.claude/skills/reforge-guide-cleanup/scripts/download_images.py --all
```

### 3. Read the inputs

For the guide you're converting, in parallel:
- `Read` the `.html` file (it's actually plain text with markdown-ish formatting markers — see "Source format" below).
- `Read` the **slices** from step 0, in order (`01.png`, `02.png`, …). Each slice is at full resolution — text is legible, callout boundaries are obvious, image positions are clear. This is the source of truth for layout. Don't read the parent `.png` directly; it comes back as a downsampled thumbnail.
- `Read` the `.txt` if present, so you know the ordered list of image filenames the body will reference. **Do not assume `.txt` order = visual order.** Treat `.txt` as the *inventory* of images; treat the slices (and the contents of each downloaded image) as the *placement* authority.
- After downloading the images, **`Read` each downloaded image** to identify its content (e.g. "this one is the Airbnb funnel diagram", "this one is the Lyft session formula", "this one is the scatter plot for ETA"). Then match each image to the paragraph or callout it visually accompanies in the slices. Don't shortcut this — without identifying contents, you'll put Shef screenshots in Lyft callouts and similar errors the user will catch immediately.

### 4. Convert content to Markdown

Translate the source into the 101-style output. See `references/format_conventions.md` for the full rules; the headline points:

- **One paragraph = one line.** The source has hard line breaks every ~70 characters (a relic of how the original page was rendered to text). Strip them. Each paragraph in the output must be a single long line — never break a sentence onto the next line just because the source did. Only insert a newline at a real paragraph boundary (blank line between paragraphs). This applies inside callouts too. The user has been explicit about this; do not regress.
- **Every image in `.txt` must end up in the `.md`.** No filtering. If `.txt` has 16 URLs, the .md has 16 `![](images/...)` references — full stop. Some of these are wide-thin (~3290×258) breadcrumb banners showing "Define liquidity → Identify driver → Define threshold" with the current section highlighted; they sit right under the corresponding `## N. Section name` header. Read each image to figure out what it is and where it goes; never drop one because it "looks decorative."
- **The body starts with `# <Title from toc.md>`** as a single H1, using the title exactly as it appears in `toc.md` (case preserved, no slug-style transformation). This is the only `#` heading in the file. The rest of the structure (`## Overview`, `## What you'll do`, `## N. Section`, `### Subsection`, `## Recap`) is unchanged — do not demote it.
- "What you'll do" is a **numbered list** (`1.`, `2.`, `3.`, `4.` — explicit numbers, not all `1.`).
- Numbered top-level sections become `## N. Section Name`.
- **Subsection headings are always `### Sub-name`. Never substitute a heading with bold text.** Real headings stay as Markdown headings; this rule applies whether the source rendered them as bold paragraphs or any other way. Inline emphasis inside a paragraph stays bold (that's a different concern).
- Inline emphasis: `*bold*` → `**bold**`, `/italic/` → `_italic_`, `***bold-italic***` → `**_bold-italic_**`. Strip the source's stray `*` / `/` markers.
- "Example" + `|` + brand-name blocks become Obsidian callouts: `>[!example]- Brand`, with every body line prefixed `>` and blank lines preserved as `>` on their own line.
- "Tip" blocks become `>[!tip]` callouts (same `>` prefix rules).
- Images: insert `![](images/<filename>)` lines at the positions shown in the screenshot, consuming the `.txt` URLs in order. The screenshot is how you know which paragraph each image sits next to.
- End with `## Recap` and bullet points.
- Use straight ASCII quotes/dashes unless the source uses curly ones intentionally — match 101.

### 5. Write the output file

Save to `<project_root>/<toc_num>_<slug>.md`. Slug is lowercase, words joined by `_`, derived from the title in `toc.md` (strip stop-words like "the" only if 101 does — compare against it).

### 6. Final structural pass (REQUIRED — never skip)

Before reporting done, do a full end-to-end comparison. This is not a quick lint pass — it's a deliberate side-by-side check of the rendered guide against the source materials. The user has been explicit that this must happen every time.

Steps, in order:

1. **Re-`Read` the slices** in order (`<folder>/slices/01.png` upward). Walk through them top to bottom and list every visible block: title, intro, each section heading, each subsection, each callout (note its brand/label), each image, the recap. (If slices are missing for any reason, re-run `slice_png.py` first.)
2. **Re-`Read` the current `<toc_num>_<slug>.md`** end to end (don't trust your memory of what you wrote).
3. **`Read` every image referenced in the .md again** if needed — re-identify what each one depicts.
4. Verify each of the following against the screenshot:
   - **H1 title** — file starts with `# <Title>` matching `toc.md` exactly, and there is no other `#` heading.
   - **Section order** — `## N.` sections appear in the same order as the screenshot, with the same numbering.
   - **Subsection coverage** — every `###` subsection visible in the screenshot is present, in order.
   - **Callout placement** — every `>[!example]-` or `>[!tip]` is in the right position relative to its surrounding paragraphs, and attributed to the right brand (Lyft, Airbnb, Shef, etc.).
   - **Image placement** — every image is next to the paragraph/inside the callout it visually belongs to, identified by its actual content. Generic formulas live outside brand callouts; brand-specific assets (logos, brand UI screenshots, brand-labeled formulas) live inside the matching brand's callout.
   - **No image lost** — **every URL in `.txt` is referenced exactly once.** Count: image refs in .md == lines in `.txt`. No exceptions, no filtering of "banner" or "decorative" images.
   - **No image invented** — every `![](images/...)` line in the .md exists as a real file.
   - **Text content** — paragraphs are in the same order as the screenshot; nothing is missing, nothing was paraphrased.
5. Verify mechanically:
   - No leftover `*foo*`, `/foo/`, stray `|` lines, or `***` from the source.
   - One paragraph = one line (no mid-sentence wraps).
   - All subsections are `###`, not `**bold**` lines.
   - Exactly one `#` heading in the file (the title from `toc.md`).
   - "What you'll do" uses `1. 2. 3. 4.` (explicit numbers).
   - Bullet-nested images use **2-space** indent, not 4 (4 = code block, image stops rendering).

If any check fails, fix and re-run the pass from step 1. Don't report the guide done until every item above is verified. Brief the user with what was checked and what (if anything) you tweaked during the pass.

## Source format quirks

The `.html` files are plain text (despite the extension). A few recurring patterns to recognize:

| Source pattern | Meaning | Output |
|---|---|---|
| 2-space indent, single line at top of file | Guide title | Filename + `# <Title from toc.md>` as the first body line |
| 6-space indent, single line | Section or subsection header | `##` or `###` depending on context |
| 6-space-indented digit on its own line, followed by 6-space-indented title | Numbered section | `## N. Title` |
| `*word*` | Bold | `**word**` |
| `/word/` | Italic | `_word_` |
| `***word***` or `****word****` | Bold-italic | `**_word_**` |
| `Example\n\n|\n\nBrand` | Branded example callout | `>[!example]- Brand` |
| `Tip` on its own line | Tip callout | `>[!tip]` |
| `<https://…>` after some text | Inline link | `[anchor text](url)` if it's clear what the anchor was, else bare URL |
| `🎉`, `✅`, etc. | Emoji | Keep as-is |
| `>` ASCII quotes, em-dashes | Match 101's choices | Don't introduce smart quotes |

Callout bodies in the source are usually just the paragraph(s) between the brand line and the next section/example/tip — the screenshot is the tiebreaker when boundaries are ambiguous.

## When things get weird

- **No `.txt` but the screenshot clearly shows images**: ask the user. Don't fabricate URLs.
- **More URLs in `.txt` than image slots visible in the screenshot**: include all of them; some might be tiny dividers (e.g. the `3290x258` strips in 114 look like horizontal rules between sections — see how 101 omits them or treats them; if in doubt, include them where the screenshot shows a thin band).
- **The page is a video, not a screenshot**: list the file with `Bash` (`ls <folder>/`), note its presence to the user, and proceed using the text alone. You can still ask the user to scrub through if a placement is ambiguous.
- **Title slug ambiguous**: prefer the title as written in `toc.md` over the title line inside the `.html`, since `toc.md` is the canonical index.

## Output checklist (final pass)

Before telling the user the guide is done:

- [ ] Output file is at `<project_root>/<toc_num>_<slug>.md`
- [ ] File starts with `# <Title from toc.md>` and contains exactly one `#` heading
- [ ] Image count in body == URLs in `.txt` (or 0)
- [ ] Every `![](images/...)` resolves to a real file
- [ ] All callouts use `>[!example]-` or `>[!tip]` syntax with proper `>` prefixes
- [ ] No stray `*`, `/`, or `|` source markers leaking through
- [ ] Section structure visually matches the screenshot
- [ ] File ends with `## Recap` and a bullet list, mirroring 101

Then report briefly: which folder, which output file, image count, anything you punted on.
