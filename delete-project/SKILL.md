---
name: delete-project
description: Use when the user wants to delete a project folder completely, together with everything Claude Code keeps about it — "удали проект", "удали проект полностью", "снеси проект", "удали папку проекта и всё что с ней связано", "почисти хвосты claude от проекта", "delete this project", "remove project and its Claude state", /delete-project <path>. Also use when the folder was already deleted by hand and its sessions, memory, trust entry, or history should be cleaned up. Can also delete the project's GitHub repo. Also use to find projects whose folders are already gone but whose Claude state is left — "найди хвосты удалённых проектов", "какие проекты удалены, а хвосты остались", "покажи мусор от удалённых проектов", "find orphaned project state", "scan for deleted projects", /delete-project --scan.
argument-hint: <project-path> [--permanent] [--github-delete] | --scan
allowed-tools: Bash, Read, Edit, AskUserQuestion
---

# Delete a project completely

Removing a folder leaves Claude Code state behind: everything is keyed by the absolute
path. `scripts/delete_project.py` removes the folder and all of that state:

| What | Where | How |
| --- | --- | --- |
| Project folder | `<path>` | to `~/.Trash` (default) or `rm -rf` with `--permanent` |
| Session transcripts and auto memory | `~/.claude/projects/<encoded-path>/`, plus dirs for subdirs of the project | same as the folder |
| Per-session state | `~/.claude/{file-history,session-env,tasks,todos,debug,shell-snapshots}/<session-id>*` | deleted |
| Trust, local MCP servers, allowedTools | `~/.claude.json` → `projects["<path>"]` and subdir keys | entries removed |
| Repo ↔ path map | `~/.claude.json` → `githubRepoPaths` | path unlinked; a repo with no paths left is dropped |
| Up-arrow prompt history | `~/.claude/history.jsonl` | lines for the project removed |
| Linked worktree of another repo | that repo's `.git/worktrees/` | `git worktree prune` |
| GitHub repo (optional) | `origin` | `gh repo delete` with `--github-delete --confirm-delete OWNER/REPO` |

References to the path in other places are **reported, not edited**: global settings,
skills, commands, agents, other projects' `.claude/settings*.json`, `.mcp.json`, and
`CLAUDE.md`, and other projects' memory. A dangling reference, such as an
`additionalDirectories` entry or an `@`-import, needs a human decision.

`~/.claude.json` and `history.jsonl` are edited in place, **without backups**: removed
entries and history lines can't be restored.

**Guards:** the script refuses to delete `/`, `~`, `~/.claude`, `~/Documents`, `~/Desktop`,
`~/Downloads`, `~/Library`, any ancestor of HOME, and anything shallower than
`/a/b/c`. It also refuses in these cases:
- a live Claude Code session runs inside the path;
- the repo has linked worktrees outside the project;
- the path is not a project itself but contains Claude Code projects (a container like
  `~/code`), unless `--include-nested` is passed.

If the folder is already gone, the script cleans up only Claude Code state.

## Scan mode (`--scan`)

Use when the user asks which deleted projects left state behind, or passes `--scan`
instead of a path. It is read-only and changes nothing:

```bash
python3 ~/.claude/skills/delete-project/scripts/delete_project.py --scan
```

It collects every path recorded in `~/.claude.json` (`projects`, `githubRepoPaths`),
`history.jsonl`, and `~/.claude/projects/*/` (`cwd` from transcripts; memory-only dirs
are matched by encoded name), then lists the ones whose folder no longer exists.
A missing subpath is folded into a missing recorded ancestor (`(+N subpath(s))`).

1. **Give the result as a markdown list**: one item per orphaned path, with a short
   line saying what's left (claude.json entries, session dirs/sessions/memory, history
   lines, GitHub repos). Long lists may be grouped by parent folder. Also list the
   "unknown path" session dirs and the "Skipped" items (volume not mounted / not
   accessible), and say that those are never cleaned automatically.
2. **Offer cleanup** of the paths the user picks, one run per path, using the normal
   procedure from step 4 (dry run, confirm, `--apply`). The folder is already gone, so
   there's no Trash/permanent choice: only `~/.claude.json` and history are edited (no
   backups), and session dirs go to the Trash. An item marked `[needs --include-nested]` needs that flag. Don't
   offer `--github-delete` here: with the folder gone there's no `origin` to read.

## Procedure

1. **Resolve the path** from `$ARGUMENTS`. If it is `--scan`, follow **Scan mode** above
   instead. The path must be absolute or `~/...`. If it's missing, ask; never assume the
   current directory. If the user named only a project, find it with
   `ls`, or in `~/.claude.json` projects, and confirm the full path.

2. **Check for sessions running inside the project.** If this session's cwd is inside the
   path, tell the user to exit, start `claude` from another directory, and invoke the skill
   again. Also mention editors, dev servers, and terminals in that folder.

3. **Look before deleting.** Show what's at stake:
   - size and top-level contents: `du -sh`, `ls`;
   - for a git repo: `git status -s`, `git log --oneline -5`, unpushed commits
     (`git log --branches --not --remotes`), stash, and the `origin` URL. Unpushed or
     uncommitted work exists only here.

4. **Dry run:**
   ```bash
   python3 ~/.claude/skills/delete-project/scripts/delete_project.py "<path>" [--permanent] [--include-nested]
   ```
   Summarise it: folder size, number of session dirs and sessions, `~/.claude.json`
   entries, history lines, and the "references elsewhere" list.

5. **Confirm with AskUserQuestion.** Offer Trash (recommended, recoverable) vs `--permanent`
   unless the user already said "навсегда" / "permanently".
   - **GitHub:** if `origin` is a GitHub repo, ask in a **separate** question whether to
     delete it too. Name the full `owner/repo` and say that code, issues, PRs, releases,
     and stars are deleted permanently. Only after an explicit yes, add
     `--github-delete --confirm-delete owner/repo`. Before `--apply`, re-run the dry run with
     these flags so the script can check the `delete_repo` scope. If the scope is missing,
     the user runs `! gh auth refresh -h github.com -s delete_repo`. The GitHub repo is
     deleted first; if that fails, nothing else is touched.

6. **Apply** with the same arguments plus `--apply`.

7. **Follow up:**
   - Validate `~/.claude.json`: `python3 -m json.tool ~/.claude.json >/dev/null`.
   - Go through the "references elsewhere" list. Offer to remove each dangling entry, such
     as an `additionalDirectories` item, a permission rule, a hook, or a CLAUDE.md line.
     Show each edit; these are other projects' or global files.
   - If the parent folder is now empty (only `.DS_Store`), offer to remove it.
   - Mention what the script can't reach: IDE recent-projects lists, shell aliases, Orca
     or other tools' workspace configs, and clones on other machines.

## Undo

The default Trash mode is recoverable. Items are in `~/.Trash` with a ` <timestamp>`
suffix. Move the folder and the `~/.claude/projects/...` dir back to their original names.
The removed `~/.claude.json` entries (trust, local MCP servers) and history lines are not
backed up: Claude Code recreates trust on the next launch in that folder. A GitHub repo deleted
with `--github-delete` cannot be restored. `--permanent` cannot be undone.
