---
name: move-project
description: Use when the user wants to rename or move a project folder (or its repo) that Claude Code has already been used in, and keep its Claude state working — "переименуй проект", "переименуй папку проекта", "переименуй репо", "перенеси проект в другую папку", "rename this project", "rename the repo folder", "move project to", /move-project <old-path> <new-path>. Also use when the user wants to add or remove git in a project, or create or delete its GitHub repo — "сделай git в проекте", "убери git", "создай репо на гитхабе", "удали репо", "git init and push to GitHub" — with or without moving it. Also use when, after a manual rename, sessions, /resume history, memory, trust, or local MCP servers "disappeared" for a project.
argument-hint: <old-path> <new-path> [--git-init|--git-remove] [--github-create [--public]|--github-delete|--github-rename]
allowed-tools: Bash, Read, Edit, AskUserQuestion
---

# Move a project without losing Claude Code state

Claude Code keys everything per project by **absolute path**. A plain `mv` orphans it.
`scripts/move_project.py` moves the folder to a new full path, which can change the parent
directory, the folder name, or both. It then remaps all of these places to the new path:

| What | Where |
| --- | --- |
| Session transcripts (`--continue`, `/resume`) and auto memory | `~/.claude/projects/<encoded-path>/` (also `<path>/subdir` dirs); `cwd` fields inside `*.jsonl` |
| Trust, local-scope MCP servers, `.mcp.json` approvals, allowedTools | `~/.claude.json` → `projects["<path>"]` (plus subdir keys) |
| Repo ↔ path map | `~/.claude.json` → `githubRepoPaths` |
| Up-arrow prompt history | `~/.claude/history.jsonl` → `project` field |
| Absolute paths in hooks, permission rules, `additionalDirectories`, MCP args, `@`-imports | `~/.claude/settings*.json`, `~/.claude/CLAUDE.md`, `~/.claude/{skills,commands,agents}`, the project's `.claude/**`, `.mcp.json`, `CLAUDE*.md`, the same files in every other known project, all `memory/*.md` |
| Git worktrees (incl. Claude's `.claude/worktrees/*`) | `git worktree repair` |

It handles both `/abs/path` and `~/path` forms. It matches whole path components only, so
`my_app` never touches `my_app-other`. Other project files that still contain the old path,
such as scripts or `package.json`, are listed but not changed.

## Git and GitHub flags

Every flag is optional. To change only git or GitHub without moving, pass the same path
twice.

| Flag | Effect |
| --- | --- |
| `--git-init` | `git init -b main`, writes a basic `.gitignore` if none exists, commits everything as "Initial commit" |
| `--git-remove` | Deletes `.git` permanently: local history, branches, and stash. Refused if the repo has linked worktrees |
| `--github-create [--public] [--github-owner ORG]` | `gh repo create OWNER/<new-folder-name>`, private by default; adds `origin` and pushes. Needs a git repo (existing or `--git-init`) and no `origin` |
| `--github-delete --confirm-delete OWNER/REPO` | `gh repo delete` of the `origin` repo, then removes `origin`. Permanent. Needs the `delete_repo` scope |
| `--github-rename` | `gh repo rename` of the `origin` repo to the new folder name; updates the `origin` URL (`--github` still works as an alias) |

`--git-init` and `--git-remove` can't be combined, and only one of the three `--github-*`
flags can be used per run. The script validates every precondition, such as an existing
`.git`, an existing `origin`, a name already taken on GitHub, or a missing scope, before it
changes anything. It also warns about files over 50 MB before a commit or push. Steps run in
this order: move → github-delete → git-remove → git-init → github-create → github-rename. If
a git or GitHub step fails, the steps after it are skipped. `~/.claude.json` →
`githubRepoPaths` is updated to match.

## Procedure

1. **Resolve arguments** from `$ARGUMENTS` or the user's words.
   - The current project path. If it's missing, ask; don't assume the current directory.
   - The **new full path**, absolute or `~/...`. It sets both the location and the folder
     name, and missing parent dirs are created. The script rejects a bare name or a relative
     path. If the user gave only a new name, build the path in the same parent dir
     (`<parent-of-old>/<name>`), show it in the plan, and pass the full path. If nothing
     should move, pass the old path again.
   - Map the user's wording to flags: "сделай git" / "init git" → `--git-init`;
     "убери git" → `--git-remove`; "создай репо на гитхабе" → `--github-create`;
     "удали репо" → `--github-delete`; "переименуй и репо" → `--github-rename`.
     If the user said "repo" or "репо" and it's unclear whether they mean the folder or
     GitHub, ask.

2. **Check for sessions running inside the project.** For a move, the script refuses to run
   if a live Claude Code session has its cwd inside the project, and that includes this
   session. If this session runs from inside the project, tell the user to exit it, start
   `claude` from another directory (e.g. `~`), and invoke the skill again. Also mention
   closing editors, dev servers, and terminals sitting in that folder. The script cannot
   detect those. A git/GitHub-only run (same path) skips this check.

3. **Dry run** and show the user the plan:
   ```bash
   python3 ~/.claude/skills/move-project/scripts/move_project.py "<old-path>" "<new-path>" [flags]
   ```
   Summarise it briefly: folder move (and `mkdir` of a new parent, if any), the git/GitHub
   steps, how many session dirs, config files, and history lines will change, any WARNING
   lines, and the "not changed" list from step 7. Before the dry run, `--github-delete` also
   needs `--confirm-delete`; see step 4.

4. **Extra confirmations for outward-facing or irreversible flags.** Get each one before
   `--apply`:
   - `--git-remove`: say plainly that local history, branches, and stash are deleted for
     good. Show `git status -s`, `git log --oneline -5`, and any unpushed commits
     (`git log @{u}..`, or say there is no upstream), then ask.
   - `--github-delete`: ask a **separate** AskUserQuestion that names the full `owner/repo`
     and says that code, issues, PRs, releases, and stars are deleted permanently. Only after
     an explicit yes, pass `--confirm-delete owner/repo`. If the scope is missing, the user
     runs `! gh auth refresh -h github.com -s delete_repo`.
   - `--github-create`: this publishes the code. If the user didn't say private or public,
     or which account or org, ask. Point out any large files the dry run reported, and any
     secrets in the tree, such as `.env` files that the generated `.gitignore` won't cover
     because a `.gitignore` already existed.
   - `--github-rename`: it changes the URL for every collaborator, CI, and deploy hook.

5. **Confirm, then apply** with the same arguments plus `--apply`. This edits global files
   (`~/.claude.json`, `~/.claude/settings.json`). Every rewritten file is first backed up to
   `~/.claude/backups/move-project-<timestamp>/` at its full path. Transcripts are not
   backed up; only their `cwd` field changes.

6. **Follow up:**
   - Validate the edited JSON files: `python3 -m json.tool <file> >/dev/null`.
   - Files listed under step 7 of the output (still containing the old path): offer to fix
     them. They are project code, so show the diff and don't rewrite them blindly.
   - WARNING lines: resolve each one. A "long path" warning means a projects dir has a
     hashed name. Move it by hand to the encoding of the new path, which is the path with
     every non-alphanumeric character replaced by `-`. A failed git or GitHub step means
     the steps after it were skipped: report which ones ran.
   - If the project moved to a new parent dir, `~/...` references in configs now point to the
     absolute new path when the target is outside HOME.
   - Tell the user what is outside the script's reach: IDE recent-projects lists and
     `.code-workspace` files, shell aliases and `~/.zshrc`, Orca or other tools' workspace
     configs, and other clones on other machines (after `--github-rename`, they run
     `git remote set-url origin <new-url>`; GitHub also redirects the old URL).

## Undo

To undo a move, run the script again with the paths swapped (`<new-path> <old-path>`). To
restore a specific file, copy it back from the backup dir. `--git-init` is undone with
`--git-remove`, and `--github-create` with `--github-delete`. **`--git-remove` and
`--github-delete` cannot be undone.**
