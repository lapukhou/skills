---
name: rag-to-plugin
description: "Prepare a RAG Obsidian wiki vault for wrapping as a Claude Code plugin: provision hybrid retrieval (BM25 index), generate the plugin manifest and a domain expert skill. Use this whenever the user wants to prepare a rag for plugin wrapping, wrap a vault as a plugin, package a knowledge base as a plugin, or refresh a vault's retrieval index and plugin files after new content was ingested — even if they just say 'упакуй vault' or 'подготовь раг к плагину'."
allowed-tools: Read, Write, Edit, Bash, Grep, Glob
---

# RAG Vault → Plugin-Ready

Prepare an Obsidian wiki vault (a "rag") to be wrapped as a self-contained Claude Code plugin: retrieval provisioned, manifest and domain skill in place. Registration, installation, and testing are out of scope — the deliverable is a vault that passes as a plugin the moment someone points a marketplace at it.

Reference implementation for the **current** naming rule (Step 3): `jtbd-odi` at `/Users/lapukhou_icloud/Documents/repo/github/lapukhou/plugin-jtbd-odi` — a self-hosting marketplace (`.claude-plugin/marketplace.json` with `source: "./"`). It is also the one vault that outgrew being a pure rag: alongside the wiki explorer it ships ODI workflow skills that consult it, so read it for the retrieval/manifest shape, not as proof that a rag must stay single-skill.

Reference implementation for everything else: the three published rags `rag-octalysis`, `rag-growth-web`, `rag-miracle-morning` under `/Users/lapukhou_icloud/Documents/repo/github/lapukhou/` (registered in the `lapukhou-rags` GitHub marketplace); three more live in `/Users/lapukhou_icloud/Documents/repo/plugins/`. Mirror their retrieval, manifest, and README conventions so the family stays uniform — but take the skill slug from Step 3, not from their older names.

## Step 0 — Inspect the vault

Before writing anything, understand what you're packaging:

1. Read the vault's `CLAUDE.md` — it states the topic scope and conventions. The plugin description, keywords, and skill triggers all derive from it.
2. List `wiki/` to learn the categories. Determine the vault format — it decides the skill's fallback path:
   - **book-course format**: has `wiki/hot.md` + `wiki/index.md` (claude-obsidian scaffold) → fallback reads `hot.md` then `index.md`
   - **master-index format**: has `wiki/_master-index.md` → fallback reads `_master-index.md` then category `_index.md` files
3. Note domain specifics that belong in the skill: evidence conventions (e.g. PubMed/DOI citations in health vaults), *synthesis* markers, applied playbooks vs pure theory.

## Step 1 — Provision retrieval (if not already provisioned)

Check: does the vault have `scripts/retrieve.py` and `.vault-meta/bm25/index.json`? If yes, skip to Step 2 (but rebuild the index if wiki pages changed since — see Update cycle).

If not, copy the retrieval scripts from the claude-obsidian plugin cache. Resolve the latest installed version dynamically:

```bash
PLUGIN=$(ls -d /Users/lapukhou_icloud/.claude/plugins/cache/agricidaniel-claude-obsidian/claude-obsidian/*/ | sort -V | tail -1)
VAULT=/path/to/vault
mkdir -p "$VAULT/bin" "$VAULT/scripts"
cp "$PLUGIN/bin/setup-retrieve.sh" "$VAULT/bin/"
cp "$PLUGIN"/scripts/{contextual-prefix.py,bm25-index.py,rerank.py,retrieve.py} "$VAULT/scripts/"
chmod +x "$VAULT/bin/setup-retrieve.sh" "$VAULT/scripts/"*.py
cd "$VAULT" && bash bin/setup-retrieve.sh --no-llm
```

Why `--no-llm`: it forces tier-3 synthetic chunk prefixes — fully local, no vault content leaves the machine, no consent prompt (the script's interactive prompt would hang a non-interactive run). Quality can be upgraded later with `--rebuild` without `--no-llm` if the user explicitly wants LLM-generated prefixes.

The scripts resolve the vault root relative to their own location (`Path(__file__).parent.parent`), so they keep working from the plugin cache after install — no path surgery needed.

Note the chunk count from the setup output for the final report. An "ollama not reachable" warning is fine: BM25 works without it; rerank activates automatically once ollama + `nomic-embed-text` are present.

Running the scripts leaves `scripts/__pycache__/` behind — Python-version-specific bytecode that must not ship to installers. Clean it up and keep it out of git:

```bash
rm -rf "$VAULT/scripts/__pycache__"
grep -q '__pycache__' "$VAULT/.gitignore" 2>/dev/null || echo '__pycache__/' >> "$VAULT/.gitignore"
# if it was ever committed: git rm -r --cached scripts/__pycache__
```

## Step 2 — Write the plugin manifest

Create `<vault>/.claude-plugin/plugin.json`. Name = vault folder name (must be kebab-case). Keep the description concrete: what corpus, what questions it answers.

```json
{
  "name": "rag-<topic>",
  "version": "1.0.0",
  "description": "<Topic> knowledge base plugin. Answers questions on <scope> via a local hybrid-retrieval wiki (BM25 + optional rerank).",
  "author": { "name": "Ihar Lapukhou", "email": "ihar.lapukhou@gmail.com" },
  "license": "MIT",
  "keywords": ["<domain>", "rag", "knowledge-base"]
}
```

Alongside the manifest, add the repo-hygiene files a published plugin needs (plugin validators flag their absence):

- **`LICENSE`** — actual license text matching the manifest's `"license"` field (copy from a sibling rag). If the vault wraps a copyrighted book, note in the README that MIT covers code and wiki structure only, not `.raw/` content.
- **`README.md`** — short: what the plugin answers, what's inside (skill / wiki / scripts / raw), install commands, license note. Mirror a sibling rag's README shape.

## Step 3 — Write the domain skill

Create `<vault>/skills/<skill-slug>/SKILL.md` from the template in `references/domain-skill-template.md` (read it now). The slug is the **plugin name plus a fixed `-wiki-explorer` suffix**: `<plugin-name>-wiki-explorer` — e.g. `jtbd-odi-wiki-explorer` for the `jtbd-odi` plugin (full name `jtbd-odi:jtbd-odi-wiki-explorer`). The redundancy with the plugin name is intentional: the skill name alone must read as "explore the <domain> wiki" wherever it surfaces, including in flat skill lists that drop the plugin prefix.

Deriving the slug from the **plugin name**, not the domain, is what keeps it mechanical — there is exactly one correct answer per vault and no judgment call about how to shorten the domain.

Vaults prepared before this rule use two older shapes and are **not** to be renamed unless the user asks: `rag-<domain>-search` (`rag-octalysis`, `rag-growth-web`, `rag-miracle-morning`) and a bare domain slug (`rag-mobile-app-growth` → `mobile-growth`, `rag-teen-sports-nutrition`, `rag-webfunnels`). New vaults use `-wiki-explorer`.

What makes these skills work — don't skip any of these when filling the template:

- **Trigger-rich description**: 10–20 concrete phrases a user would actually say, harvested from the vault's actual categories and terminology (frameworks, author names, jargon). This is the only thing Claude sees before deciding to load the skill.
- **Grounding rule**: the skill must instruct to answer from retrieved pages with citations, and to say explicitly when the vault has no relevant content instead of improvising. Small vaults (< ~30 chunks) should state their narrow coverage in the skill body.
- **Correct fallback** for the vault format (Step 0).
- **Vault layout section** listing the real categories — it doubles as a retrieval hint.
- **Domain conventions** observed in Step 0 (DOI preservation, playbook preference, *synthesis* markers).
- **Comma-separated `allowed-tools`** (`Read, Bash, Grep, Glob`) — the spec expects commas; a space-separated list risks parsing as one unknown tool name and silently breaking the restriction.

## Refresh (vault re-ingested after preparation)

When wiki content changed since the last preparation, rebuild the index and bump `version` in `plugin.json` so downstream installs see the change:

```bash
cd <vault>
python3 scripts/contextual-prefix.py --all   # incremental: only changed pages
python3 scripts/bm25-index.py build          # full rebuild, cheap
```

## Report

Tell the user: plugin name, skill name (`<plugin>:<skill>`), chunk count, and what was written where. The vault is now plugin-ready; registering it in a marketplace and installing it are separate steps the user drives. If several vaults were prepared, use a table.
