---
name: book-processor
description: "Process books in HTML/XHTML format — extract key ideas, frameworks, and actionable principles, then save structured notes as .md files. Use this skill whenever the user asks to process, study, analyze, or extract knowledge from a book (HTML, XHTML files, EPUB converted to HTML, or any multi-file book). Also trigger when the user says 'read this book', 'make notes from the book', 'extract frameworks', 'process chapters', or references a folder with HTML/XHTML book files they want to turn into usable knowledge."
---

# Book Processor

Turn books in HTML format into structured, actionable knowledge for digital product development.

The goal is not an academic summary — it's a practical extraction of ideas and frameworks that can be applied when building products (mobile apps, web apps, SaaS). Think of the output as a "cheat sheet" a product developer would pin above their desk.

## When to use

- User points you at a folder with HTML/XHTML files (a book split by chapters)
- User asks to "process", "study", "extract knowledge from", or "make notes from" a book
- User drops an HTML file and wants key takeaways

## Process

### Step 1: Discover and map the book

Scan the folder to understand the book's structure:

1. List all HTML/XHTML files (`.html`, `.htm`, `.xhtml`), sort them in reading order (by filename, or by internal navigation links)
2. For each file, extract the chapter/section title from `<h1>`–`<h3>` or `<title>`
3. Create a table of contents showing the full structure

Present the TOC to the user and confirm before proceeding. The user might want to skip certain chapters (appendices, bibliography, etc.) or prioritize specific ones.

### Step 2: Clean and read

For each chapter file:

1. Strip away navigation, headers/footers, scripts, styles, ads — keep only the content body
2. **Extract and view images**: Look for `<img>` tags in the HTML/XHTML. Resolve image paths relative to the source file (e.g., `../images/diagram.png` → full path). Use the Read tool to view each image — diagrams, charts, matrices, infographics, and illustrations often contain key frameworks, models, or data that are not repeated in the text. Decorative images (icons, dividers, publisher logos) can be skipped.
3. Read the clean text together with the image content, focusing on:
   - **Core ideas** — what is the author arguing or teaching?
   - **Frameworks and models** — any structured approaches, matrices, step-by-step methods (often presented as diagrams/charts in images)
   - **Principles and rules** — "always do X", "never do Y", heuristics
   - **Examples and case studies** — but only capture the lesson, not the full story
   - **Definitions** — key terms the author introduces or redefines

Use a script (see `scripts/clean_html.py`) to strip HTML boilerplate before reading, so you spend context on content, not markup. The script preserves `<img>` src attributes — use them to locate and view the actual image files.

### Step 3: Write chapter notes

For each chapter, create a note following this structure:

```markdown
# Chapter N: [Title]

## Core Idea
[1-3 sentences — what is this chapter about and why does it matter]

## Key Concepts
- **[Concept name]**: [Concise explanation]
- ...

## Frameworks / Models
### [Framework name]
[Description + how to apply it]

## Principles
- [Actionable principle 1]
- [Actionable principle 2]
- ...

## Product Application
[How these ideas apply to building digital products — concrete suggestions]
```

The "Product Application" section is the most valuable part. Connect the book's ideas to real product decisions: feature prioritization, user onboarding, retention mechanics, pricing, UX patterns, team organization, etc.

### Step 4: Create the synthesis

After processing all chapters, create two separate summary files:

**`overview.md`** — the big picture:
```markdown
# [Book Title] — Overview

## About
- **Author**: [name]
- **Core thesis**: [1-2 sentences]
- **Who should read this**: [target audience]

## Table of Contents
(list of all chapters)

## Key Takeaways
1. [Most important idea]
2. [Second most important idea]
3. ...
(5-7 takeaways max)
```

**`frameworks.md`** — a consolidated reference of all frameworks:
```markdown
# [Book Title] — Frameworks & Tools

## [Framework 1 name]
**From:** Chapter N
**What it is:** [brief description]
**How to apply:** [step-by-step or decision criteria]
**Product context:** [when to use this in product development]

## [Framework 2 name]
...
```

The frameworks file is the main deliverable — a reusable reference the user can consult when making product decisions.

### Step 5: Organize and output

After processing, organize the book folder into a clean structure:

1. **Move** all source HTML/XHTML files into `sources/text/`
2. **Move** all referenced image files (resolve relative paths from HTML `<img>` tags) into `sources/images/`
3. **Delete** any intermediate `.txt` files created during cleaning
4. **Save** results in a `book_digest/` subdirectory

Final folder structure:

```
book-folder/
├── sources/
│   ├── text/            ← original HTML/XHTML files
│   │   ├── chapter-01.html
│   │   ├── chapter-02.html
│   │   └── ...
│   └── images/          ← image files referenced in the book (if any)
│       ├── diagram.png
│       └── ...
└── book_digest/         ← processed output
    ├── overview.md      ← book overview (always a separate file)
    ├── frameworks.md    ← frameworks reference (always a separate file)
    └── chapters.md      ← all chapter notes in one file
```

- **`overview.md`** and **`frameworks.md`** are always separate files — never merge them into the chapter notes file.
- **`chapters.md`** contains all chapter notes in reading order, separated by `---` horizontal rules.
- Always use these exact filenames: `overview.md`, `frameworks.md`, `chapters.md`.
- Do NOT create separate .md files per chapter — all chapter notes go into the single `chapters.md` file.
- Always clean up: move text sources into `sources/text/`, images into `sources/images/`, delete `.txt` intermediates.
- If the book has no images, don't create `sources/images/`.

## Processing strategy for large books

A book may exceed context limits. Handle this by:

1. Processing chapters one at a time (or in small batches of 2-3)
2. After each batch, append the notes to the single output file immediately — don't hold everything in memory
3. At the end, read the accumulated chapter notes to prepend the overview and frameworks sections

If a single chapter is too large, split it and process in parts, then merge the notes into one section.

## Language

Write notes in the same language as the book. If the book is in English, notes are in English. If the user explicitly asks for notes in a different language, follow their preference.

## What NOT to do

- Don't copy large blocks of text verbatim — summarize and distill
- Don't include filler, chapter intros that just preview what's coming, or "in this chapter we learned" recaps
- Don't create overly academic or theoretical notes — keep them practical
- Don't skip the "Product Application" section, it's the whole point
- Don't process the entire book in one pass if it's large — work chapter by chapter
