---
name: obsidian-rag-init
description: Initializes a personal knowledge base / RAG repository in the LLM-as-author pattern (Karpathy's approach) — the LLM authors a Markdown wiki compiled from raw source material, the human reads and asks questions. Scaffolds the standard structure (`raw/` flat inbox, `wiki/` with per-category subfolders and `_index.md` files, `outputs/`) plus topic-aware `README.md` and `CLAUDE.md`. Use this skill whenever the user wants to create, init, scaffold, or set up a new knowledge base, RAG repository, research vault, personal wiki, Obsidian vault for research, or any folder where they plan to collect sources on a topic and have the LLM organize them. Triggers on phrases like "init a RAG repo on Y", "create a knowledge base for X", "set up an Obsidian vault for research on Z", "scaffold a research repo", "сделай базу знаний по теме", "хочу собирать материалы по X в одном месте", "инициализируй KB", "разверни RAG здесь". Strongly prefer this skill over manually creating folders and writing READMEs by hand whenever the user mentions any kind of knowledge base, research vault, RAG project, or wiki on a specific topic — even if they don't say the words "knowledge base" explicitly but describe wanting a place to "compile articles", "build a wiki from sources", or "have Claude maintain a topic library".
---

# RAG Init

Scaffold a knowledge base / RAG repository following the **LLM-as-author** pattern: the human curates source material in `raw/` (flat inbox), the LLM authors a Markdown wiki in `wiki/` organized into per-category subfolders, and query results land in `outputs/`. The repository is also a working Obsidian vault out of the box.

## When this fires

The user wants to start a new topic-focused knowledge collection where the LLM will be the writer-in-chief. They've typically just created an empty folder (often already opened as an Obsidian vault) and want to scaffold it.

Common surface phrases — many won't say "knowledge base" explicitly:
- "init a RAG repo on [topic]" / "create a knowledge base for [topic]"
- "scaffold a research repo" / "set up a vault to collect articles on [topic]"
- "I want a place where Claude maintains a wiki on [topic]"
- in Russian: "сделай базу знаний по [тема]", "инициализируй KB здесь", "разверни структуру для исследования [тема]"

If the user is *already inside* a populated KB created by this skill and asks to add new articles or compile, **this skill does not apply** — the local `CLAUDE.md` inside that KB takes over.

## Default behavior

Scaffold **in place** in the current working directory. The user is expected to have already created and `cd`-ed into the folder (often opened as an Obsidian vault). Do not create a wrapper folder unless the user explicitly asks.

The default documentation language is **English**. Always confirm with the user before writing — if they're working in Russian or another language, ask which language they want for `README.md`, `CLAUDE.md`, `wiki/_master-index.md`, and the per-category `_index.md` files.

## The architecture you are scaffolding

```
<cwd>/
├── README.md                       # Human-facing overview
├── CLAUDE.md                       # Instructions for Claude (the LLM author)
│
├── raw/                            # Flat inbox — read-only for the LLM, dump anything here
│   └── images/                     #   Images (Obsidian Web Clipper drops them here)
│
├── wiki/                           # LLM-authored, organized by category
│   ├── _master-index.md            #   Top-level table of contents (underscore = sorts first)
│   └── <category-slug>/            #   One folder per starter category
│       └── _index.md               #     Category-level index (stub at init)
│
└── outputs/                        # Q&A artifacts (reports, charts, slide decks)
```

### Architectural invariants the scaffold must encode

These are the load-bearing rules of the pattern. They live in `README.md` and `CLAUDE.md` so the discipline survives across sessions.

1. **`raw/` is read-only for the LLM, mostly flat.** The human dumps sources here; the LLM only reads. Default layout is flat, but **bundled subdirectories are allowed** when several files belong together (e.g., `raw/<bundle>/` containing a PDF deck + its MD transcript + supporting images). When a `raw/<bundle>/` contains a `README.md`, that file is a context document — the LLM must read it FIRST and treat the whole bundle as one source unit (one wiki article, not one per file). The only special-purpose subfolder is `raw/images/` (a Web Clipper convention).
2. **`wiki/` is LLM-authored only.** The human does not edit `wiki/` files directly. Otherwise the invariant "wiki is derivable from raw/" breaks, and linting becomes meaningless.
3. **Category folders are structure, not content.** Pre-creating `wiki/<category>/` folders + their `_index.md` stubs at init is **scaffold**, not seeded articles. Real articles still only appear when material lands in `raw/`. The LLM may reorganize folders later as the topic evolves.
4. **`outputs/` holds query artifacts.** Useful results often migrate back into `wiki/` to enrich the base.
5. **Markdown + folders is the source of truth.** No DBs, no proprietary formats. Plain text survives any tool.
6. **Provenance.** Every non-trivial claim in `wiki/` should be traceable to a file in `raw/`.
7. **The "Sources" section in `wiki/_master-index.md` is a hash-keyed registry, not just a list of paths.** Each entry records `path — sha256:<first-16-hex> — date`, and `compile` is hash-driven: unchanged files are skipped, new files are added, and files whose hash differs from the registry are re-read with their dependent articles updated. `raw/images/` is excluded. Without the hash, a same-name re-edited file would be silently ignored.

If you find yourself tempted to weaken any of these (e.g., "just this once let me edit a wiki file manually"), don't. The discipline is the product.

## Workflow

### Step 1 — Interview (concise, one message)

Combine into one short ask:

1. **Topic** — what is this KB about? Push for narrow framing. "Mobile App Growth" is a good scope; "tech in general" is too broad and produces a vague wiki. If the user gave the topic in their initial request, just confirm it.
2. **Language** for documentation — default English, but ask.

If the user already gave both, skip the interview and confirm what you inferred in one sentence before proceeding.

### Step 2 — Verify the target directory

Run `pwd` and list the contents.

Acceptable preexisting content: `.obsidian/`, `.git/`, `.gitignore`, `.DS_Store`. If `README.md` already exists, ask whether to overwrite or pick a different filename.

If the directory has substantive other content (other code, other folders), **stop and ask** — the user may have invoked this in the wrong place.

### Step 3 — Generate a topic-specific taxonomy

Based on the topic, generate a starter taxonomy of **8–14 categories** that genuinely cover the field. This taxonomy drives both the `CLAUDE.md` reference list and the actual folder structure under `wiki/`.

Quality bar:
- Use **domain-standard terminology** (an expert would recognize these as natural divisions)
- Cover **both conceptual and applied** angles where the field has them
- Don't be generic — avoid filler categories like "Miscellaneous", "Other", "General"
- Include practical buckets like **Frameworks**, **Cases**, **Tools** when the field has them

Examples (illustrative, not prescriptive):

- *Mobile App Growth* → Acquisition, ASO, Activation & Onboarding, Retention, Engagement, Monetization, Analytics & Metrics, Growth Loops, Frameworks, Cases, Tools
- *Macroeconomics* → Monetary Policy, Fiscal Policy, Inflation, Labor Markets, Trade & FX, Business Cycles, Frameworks, Indicators, Historical Episodes, Schools of Thought
- *Modern Generative AI* → Architectures, Training, Inference, Evaluation, Alignment, Tooling, Datasets, Benchmarks, Frameworks, Cases, Open Problems

For each category, derive a **slug** for the folder name: lowercase, dashes for spaces, no punctuation. Examples:
- "Activation & Onboarding" → `activation-and-onboarding`
- "Analytics & Metrics" → `analytics-and-metrics`
- "Schools of Thought" → `schools-of-thought`

### Step 4 — Scaffold the structure

Single bash block:

```bash
mkdir -p raw/images wiki outputs
mkdir -p wiki/<slug-1> wiki/<slug-2> ... wiki/<slug-N>
touch raw/.gitkeep raw/images/.gitkeep outputs/.gitkeep
```

(One `mkdir -p` for each category slug — list them all on one line.)

### Step 5 — Write the documentation files

Read templates from this skill's `assets/` directory and write them into the KB:

- `assets/README.md.template` → `<cwd>/README.md`
- `assets/CLAUDE.md.template` → `<cwd>/CLAUDE.md`
- `assets/wiki-master-index.md.template` → `<cwd>/wiki/_master-index.md`
- `assets/wiki-category-index.md.template` → one copy per category at `<cwd>/wiki/<slug>/_index.md`

Replace placeholders:

| Placeholder | Replace with |
|---|---|
| `{{TOPIC}}` | Topic in title case (e.g., "Mobile App Growth") |
| `{{TOPIC_LOWERCASE}}` | Lowercase form for prose (e.g., "mobile app growth") |
| `{{DATE}}` | Today's date in `YYYY-MM-DD` format |
| `{{TAXONOMY_BULLETS}}` | For `CLAUDE.md`: bulleted list, format `- **Category Name** (folder: \`<slug>\`) — one-line description` |
| `{{TAXONOMY_LINKS}}` | For `_master-index.md`: bulleted list of `[[<slug>/_index\|Category Name]] — short description` lines, one per category |
| `{{CATEGORY_TITLE}}` | For each per-category `_index.md`: the category's display name |
| `{{CATEGORY_SLUG}}` | For each per-category `_index.md`: the category's folder slug |
| `{{CATEGORY_DESCRIPTION}}` | For each per-category `_index.md`: a one-sentence description of what falls in this category |

If the user chose a non-English language for documentation, **translate the prose** but keep these untouched:
- Code blocks, paths, directory names, file names, slugs
- The `[[wiki-link]]` syntax
- Frontmatter keys (`title`, `type`, `tags`, etc.) — translate values, not keys
- Architectural terms that are de facto English in the domain (e.g., "wiki", "markdown", "Obsidian", "RAG")

### Step 6 — Tell the user what's next

Brief confirmation, in 4-6 lines:
1. Structure is scaffolded; categories pre-created as folders in `wiki/`
2. Open the folder in Obsidian (if not already)
3. Workflow: drop sources into `raw/` (Web Clipper writes to `raw/images/` automatically), then ask Claude to "compile the wiki"
4. The local `CLAUDE.md` will guide Claude in future sessions on this project

Do not write a long summary or repeat the architecture diagram — they can read README.md.

## Edge cases & guardrails

- **Non-empty target directory.** If there's substantive content (more than `.obsidian/`, `.git/`, `.DS_Store`), stop and confirm before writing anything.
- **`README.md` already exists.** Ask whether to overwrite or pick a different filename.
- **User invoked from inside an existing KB this skill made.** Detect by checking for `CLAUDE.md` mentioning "LLM-as-author" or the matching structure. If detected, don't re-scaffold — point them at the local `CLAUDE.md` for ongoing work instead.
- **Vague topic.** If the user says "tech" or "everything I'm reading", push back once: a vague KB compiles into vague articles. Suggest narrowing.
- **User wants existing files moved into `raw/`.** Don't move automatically. Tell them where to drop files; let them place them themselves.

## Don'ts

- Don't run `git init` — the user may be adding this to an existing repo.
- Don't create starter wiki **articles**. Pre-creating empty category folders + their `_index.md` stubs is fine (that's scaffold); writing actual content articles is not.
- Don't seed example sources in `raw/`.
- Don't run `npm`, `pip`, or any installer. This is a static-Markdown project.
- Don't create a wrapper folder unless the user explicitly asks. Default is in-place at cwd.
- Don't restate the architecture diagram in chat. It's in the README.
- Don't recreate `raw/articles/` or `raw/notes/` subfolders. `raw/` is intentionally flat — the only subfolder is `raw/images/`.
