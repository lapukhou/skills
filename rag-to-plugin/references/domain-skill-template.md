# Domain Skill Template

Template for `<vault>/skills/<plugin-name>-wiki-explorer/SKILL.md` (skill name = `<plugin-name>-wiki-explorer`, per Step 3 of the parent skill). Replace every `{{placeholder}}`; pick ONE fallback variant; keep the rest verbatim — every rag plugin uses this body shape, and uniformity is what makes the family maintainable. Only the *name* changed with the `-wiki-explorer` rule; older vaults still carry `rag-<domain>-search` or a bare domain slug and are left as-is.

```markdown
---
name: {{plugin-name}}-wiki-explorer
description: "Answer questions about {{domain}} from a local RAG knowledge base{{, built on <book/corpus> if applicable}}. Triggers on: {{10-20 comma-separated phrases: domain terms, framework names, author names, jargon, casual phrasings — harvested from the vault's categories and CLAUDE.md}}."
allowed-tools: Read, Bash, Grep, Glob
---

# {{Domain Title}} Knowledge Base (RAG)

Answer questions about {{domain}} using the wiki vault shipped with this plugin. Ground answers in retrieved pages and cite them — do not answer from general knowledge alone when the vault has relevant content.
{{If the vault has a special character, add one sentence: applied-toolkit vault with playbooks / health-sensitive domain with PubMed evidence trail / young vault with narrow coverage (name the covered topics).}}

## How to answer a question

1. **Retrieve** — run hybrid retrieval over the vault:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/retrieve.py" "<user question>" --top 5
   ```

   Output is JSON on stdout (diagnostic lines may precede it). Each candidate has `absolute_path`, `snippet`, and scores.{{For large vaults (200+ chunks) add: For broad questions, retrieve twice with rephrased queries and merge.}}

2. **Read** — Read the top 2–4 candidate pages (`absolute_path`). Pages are Obsidian markdown with frontmatter and `[[wikilinks]]`. Follow 1–2 wikilinks if the answer spans articles.

3. **Synthesize** — answer in the user's language, citing pages by name. {{Domain conventions: preserve DOI/PubMed refs for medical claims / prefer playbooks for design-audit requests / quote definitions exactly as the book states them.}} Claims marked *synthesis* are the wiki's own cross-source conclusions — flag them as such. If the vault has no relevant content, say so explicitly rather than improvising.

## Fallback (exit code 10 or script failure)

{{VARIANT A — book-course format (hot.md + index.md):}}
1. Read `${CLAUDE_PLUGIN_ROOT}/wiki/hot.md` (recent context).
2. Read `${CLAUDE_PLUGIN_ROOT}/wiki/index.md` (master catalog).
3. Read the relevant `_index.md` and 3–5 pages.

{{VARIANT B — master-index format (_master-index.md):}}
1. Read `${CLAUDE_PLUGIN_ROOT}/wiki/_master-index.md` (master catalog with sources registry).
2. Read the relevant category `_index.md`, then the 3–5 most relevant articles.

## Vault layout

{{List the real wiki/ categories with one-phrase descriptions. For many categories, a single paragraph of inline `category/` names is fine. Mention the master catalog file and that raw/ or .raw/ sources are never modified.}}

## Index maintenance

After wiki pages change:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/contextual-prefix.py" --all
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bm25-index.py" build
```
```

## Why each part matters

- **description** — the only text Claude sees before deciding to load the skill; thin triggers = skill never fires. Harvest phrases from what users would actually ask, not from the vault's internal vocabulary alone.
- **allowed-tools with commas** — the frontmatter spec expects a comma-separated list; space-separated values risk parsing as a single unknown tool name, silently voiding the restriction.
- **Grounding + honesty rule** — without it the skill degrades into answering from general knowledge, which defeats the vault's provenance guarantees.
- **`${CLAUDE_PLUGIN_ROOT}`** — the plugin installs into a cache directory that differs per machine; any hardcoded path breaks on install.
- **Fallback** — `retrieve.py` exits 10 when the index is missing (e.g. someone installed from git without `.vault-meta/`); the skill must still work, just slower.
- **Index maintenance** — the cache copy ships its own index; stale-index symptoms (new pages never retrieved) are otherwise hard to diagnose from outside.
