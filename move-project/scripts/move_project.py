#!/usr/bin/env python3
"""Rename/move a project folder and carry Claude Code's per-path state along.

Usage:
  move_project.py OLD_PATH NEW_PATH [flags]            # dry run: print the plan
  move_project.py OLD_PATH NEW_PATH [flags] --apply    # do it
  git:     --git-init      git init -b main + .gitignore (if missing) + initial commit
           --git-remove    delete .git (history, branches, stash) -- irreversible
  GitHub:  --github-create [--public] [--github-owner ORG]   new repo from the project, push
           --github-delete --confirm-delete OWNER/REPO       delete origin repo -- irreversible
           --github-rename                                   rename origin repo to NEW's basename
  other:   --force-running proceed even if a live Claude session runs inside OLD_PATH

NEW_PATH is the full target path (absolute or ~/...): it sets both the new location and the
new folder name. Missing parent dirs are created. NEW_PATH may equal OLD_PATH when a git/GitHub
flag is given: then only the git/GitHub steps run.
Every file it rewrites is first copied to ~/.claude/backups/move-project-<ts>/.
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HOME = Path.home()
CLAUDE = HOME / ".claude"
CLAUDE_JSON = HOME / ".claude.json"
PROJECTS = CLAUDE / "projects"
TEXT_EXT = {".json", ".md", ".sh", ".py", ".js", ".mjs", ".ts", ".toml", ".yaml", ".yml", ".txt", ""}

ap = argparse.ArgumentParser()
ap.add_argument("old")
ap.add_argument("new")
ap.add_argument("--apply", action="store_true")
ap.add_argument("--git-init", action="store_true")
ap.add_argument("--git-remove", action="store_true")
ap.add_argument("--github-create", action="store_true")
ap.add_argument("--public", action="store_true")
ap.add_argument("--github-owner")
ap.add_argument("--github-delete", action="store_true")
ap.add_argument("--confirm-delete")
ap.add_argument("--github-rename", action="store_true")
ap.add_argument("--github", dest="github_rename", action="store_true", help=argparse.SUPPRESS)
ap.add_argument("--force-running", action="store_true")
a = ap.parse_args()

OLD = os.path.realpath(os.path.expanduser(a.old))
_new = os.path.expanduser(a.new)
if not os.path.isabs(_new):
    sys.exit(f"error: NEW_PATH must be a full path (absolute or ~/...), got {a.new!r}; "
             f"e.g. {os.path.join(os.path.dirname(OLD), a.new)}")
_new = os.path.normpath(_new)
# the target doesn't exist yet: resolve symlinks (/tmp -> /private/tmp) in its parent only
NEW = os.path.join(os.path.realpath(os.path.dirname(_new)), os.path.basename(_new))
APPLY = a.apply
BACKUP = CLAUDE / "backups" / f"move-project-{time.strftime('%Y%m%d-%H%M%S')}"
warnings, actions = [], []


def enc(p):  # Claude Code's ~/.claude/projects/<dir> naming
    return re.sub(r"[^A-Za-z0-9]", "-", p)


def remap(p):
    if p == OLD or p.startswith(OLD + "/"):
        return NEW + p[len(OLD):]
    return p


def tilde(p):
    h = str(HOME)
    return "~" + p[len(h):] if p.startswith(h + "/") else None


# old path not followed by a path-name char, so /x/foo doesn't hit /x/foo-bar
PAIRS = [(re.compile(re.escape(OLD) + r"(?![\w.-])"), NEW)]
if tilde(OLD):  # ~/old -> ~/new, or the absolute path if NEW is outside HOME
    PAIRS.append((re.compile(re.escape(tilde(OLD)) + r"(?![\w.-])"), tilde(NEW) or NEW))


def sub_paths(s):
    for rx, rep in PAIRS:
        s = rx.sub(lambda _m, r=rep: r, s)
    return s


def log(msg):
    actions.append(msg)
    print(("  [apply] " if APPLY else "  [plan]  ") + msg)


def backup(path):
    path = Path(path)
    if not path.exists():
        return
    dst = BACKUP / str(path).lstrip("/")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dst)


def write_text(path, text):
    backup(path)
    tmp = Path(str(path) + ".rename-tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def rewrite_file(path, label=None):
    path = Path(path)
    try:
        if not path.is_file() or path.stat().st_size > 2_000_000:
            return
        src = path.read_text()
    except (UnicodeDecodeError, OSError):
        return
    out = sub_paths(src)
    if out != src:
        n = sum(len(rx.findall(src)) for rx, _ in PAIRS)
        log(f"rewrite {n} path ref(s) in {label or path}")
        if APPLY:
            write_text(path, out)


def rewrite_tree(root, exts=TEXT_EXT):
    root = Path(root)
    if not root.is_dir():
        return
    for p in root.rglob("*"):
        if p.is_file() and p.suffix in exts and ".git" not in p.parts and "node_modules" not in p.parts:
            rewrite_file(p)


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True)


def finish():
    print()
    for w in warnings:
        print(f"WARNING: {w}")
    if APPLY:
        print(f"\nDone: {len(actions)} action(s). Backups of rewritten files: {BACKUP}")
    else:
        print(f"\nDry run: {len(actions)} action(s) planned. Re-run with --apply to execute.")
    sys.exit(0)


GITIGNORE = """.DS_Store
node_modules/
.env
.env.*
.venv/
__pycache__/
.claude/settings.local.json
"""

# ---------------------------------------------------------------- preflight
print(f"OLD: {OLD}\nNEW: {NEW}\nmode: {'APPLY' if APPLY else 'DRY RUN'}\n")
MOVING = NEW != OLD
if not os.path.isdir(OLD):
    sys.exit(f"error: {OLD} is not a directory")
if not MOVING and not (a.git_init or a.git_remove or a.github_create or a.github_delete or a.github_rename):
    sys.exit("error: NEW_PATH is the same as OLD_PATH and no git/GitHub flag is given")
if MOVING and NEW.startswith(OLD + "/"):
    sys.exit("error: NEW_PATH is inside OLD_PATH")
if MOVING and os.path.lexists(NEW):
    sys.exit(f"error: {NEW} already exists")

if a.git_init and a.git_remove:
    sys.exit("error: --git-init and --git-remove are mutually exclusive")
if sum(map(bool, [a.github_create, a.github_delete, a.github_rename])) > 1:
    sys.exit("error: use only one of --github-create / --github-delete / --github-rename")
if (a.public or a.github_owner) and not a.github_create:
    sys.exit("error: --public / --github-owner only apply to --github-create")
if a.confirm_delete and not a.github_delete:
    sys.exit("error: --confirm-delete only applies to --github-delete")
if a.github_create and a.git_remove:
    sys.exit("error: --github-create needs a git repo; it can't be combined with --git-remove")

gitp = Path(OLD) / ".git"
has_git = gitp.exists()
r = git("remote", "get-url", "origin", cwd=OLD) if has_git else None
has_origin = bool(r and r.returncode == 0)
remote_url = r.stdout.strip() if has_origin else ""
m = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?/?$", remote_url)
gh_repo = f"{m.group(1)}/{m.group(2)}" if m else None
new_base = os.path.basename(NEW)

if a.git_init and has_git:
    sys.exit("error: --git-init: the project is already a git repo")
if a.git_remove:
    if not has_git:
        sys.exit("error: --git-remove: the project is not a git repo")
    if not gitp.is_dir():
        sys.exit("error: --git-remove: the project is a linked worktree; remove it with `git worktree remove` from the main repo")
    wts = [l for l in git("worktree", "list", "--porcelain", cwd=OLD).stdout.splitlines() if l.startswith("worktree ")]
    if len(wts) > 1:
        sys.exit("error: --git-remove: the repo has linked worktrees, remove them first:\n  "
                 + "\n  ".join(w[9:] for w in wts[1:]))
    if gh_repo and not a.github_delete:
        warnings.append(f"--git-remove: the GitHub repo {gh_repo} stays; add --github-delete to remove it too")
if (a.github_create or a.github_delete or a.github_rename):
    if not shutil.which("gh"):
        sys.exit("error: GitHub flags need the gh CLI (brew install gh)")
    auth = gh("auth", "status", "--active", "--hostname", "github.com")
    if auth.returncode:
        sys.exit("error: gh is not logged in; run `gh auth login`")
create_repo = None
if a.github_create:
    if not has_git and not a.git_init:
        sys.exit("error: --github-create: the project is not a git repo; add --git-init")
    if has_origin:
        sys.exit(f"error: --github-create: remote origin already exists ({remote_url})")
    owner = a.github_owner or gh("api", "user", "-q", ".login").stdout.strip()
    if not owner:
        sys.exit("error: --github-create: can't detect the GitHub login; pass --github-owner")
    create_repo = f"{owner}/{new_base}"
    if gh("repo", "view", create_repo, "--json", "name").returncode == 0:
        sys.exit(f"error: --github-create: {create_repo} already exists on GitHub")
if a.github_delete:
    if not gh_repo:
        sys.exit("error: --github-delete: origin is not a GitHub repo")
    if a.confirm_delete != gh_repo:
        sys.exit(f"error: --github-delete is irreversible; confirm with --confirm-delete {gh_repo}")
    if "delete_repo" not in auth.stdout + auth.stderr:
        sys.exit("error: gh token lacks the delete_repo scope; run `gh auth refresh -h github.com -s delete_repo`")
if a.git_init or a.github_create:
    big = []
    for root, dirs, files in os.walk(OLD):
        dirs[:] = [x for x in dirs if x not in (".git", "node_modules", ".venv")]
        for fn in files:
            p = os.path.join(root, fn)
            try:
                if os.path.getsize(p) > 50_000_000:
                    big.append(f"{os.path.relpath(p, OLD)} ({os.path.getsize(p) // 1_000_000} MB)")
            except OSError:
                pass
    if big:
        warnings.append("files over 50 MB will be committed (GitHub rejects >100 MB; consider .gitignore or LFS):\n  "
                        + "\n  ".join(big[:20]))

live = []
for f in (CLAUDE / "sessions").glob("*.json") if MOVING else []:
    try:
        s = json.loads(f.read_text())
        os.kill(int(s["pid"]), 0)
    except Exception:
        continue
    if remap(s.get("cwd", "")) != s.get("cwd", ""):
        live.append(f"pid {s['pid']} ({s.get('name') or s.get('sessionId')}) cwd={s['cwd']}")
if live:
    print("Live Claude Code sessions inside the project:\n  " + "\n  ".join(live))
    if not a.force_running:
        sys.exit("error: exit those sessions first (or pass --force-running)")

# ---------------------------------------------------------------- 1. move folder
if MOVING:
    print("1. Folder")
    if not os.path.isdir(os.path.dirname(NEW)):
        log(f"mkdir -p {os.path.dirname(NEW)}")
        if APPLY:
            os.makedirs(os.path.dirname(NEW))
    log(f"mv {OLD} -> {NEW}")
    if APPLY:
        try:
            os.rename(OLD, NEW)
        except OSError:  # EXDEV: target on another volume
            shutil.move(OLD, NEW)
LIVE_ROOT = NEW if APPLY else OLD  # where the project files are right now

# ---------------------------------------------------------------- 2. git & GitHub
print("2. Git & GitHub")
gitp = Path(LIVE_ROOT) / ".git"
if has_git and MOVING:
    inner = []
    if gitp.is_dir():
        for gd in (gitp / "worktrees").glob("*/gitdir"):
            wt = os.path.dirname(gd.read_text().strip())
            if remap(wt) != wt:
                inner.append(remap(wt))
    log("git worktree repair" + (f" (+{len(inner)} worktree(s) inside the project)" if inner else ""))
    if APPLY:
        r = git("worktree", "repair", *inner, cwd=NEW)
        if r.returncode:
            warnings.append(f"git worktree repair: {r.stderr.strip()}")
        r = git("worktree", "repair", cwd=NEW)
        if r.returncode:
            warnings.append(f"git worktree repair: {r.stderr.strip()}")
elif not has_git and not a.git_init:
    print("  not a git repo")

ok = True  # a failed git/GitHub step skips the ones after it


def step(msg):
    """Log a step; True if it should be executed now."""
    if APPLY and not ok:
        print(f"  [skip]  {msg} (an earlier git/GitHub step failed)")
        return False
    log(msg)
    return APPLY


def fail(msg):
    global ok
    warnings.append(msg)
    ok = False


gh_paths_drop = gh_paths_add = None  # githubRepoPaths changes for section 3
new_gh_repo = None

if a.github_delete:
    if step(f"gh repo delete {gh_repo} (IRREVERSIBLE: code, issues, PRs, releases) + git remote remove origin"):
        r = gh("repo", "delete", gh_repo, "--yes")
        if r.returncode:
            fail(f"gh repo delete failed: {r.stderr.strip()}")
        else:
            git("remote", "remove", "origin", cwd=LIVE_ROOT)
    if ok:
        gh_paths_drop = gh_repo

if a.git_remove:
    if step(f"rm -rf {LIVE_ROOT}/.git (IRREVERSIBLE: local history, branches, stash)"):
        shutil.rmtree(gitp)
    if ok and gh_repo:
        gh_paths_drop = gh_repo

if a.git_init:
    ign = Path(LIVE_ROOT) / ".gitignore"
    if not ign.exists() and step("create .gitignore (.DS_Store, node_modules, .env*, .venv, __pycache__, settings.local.json)"):
        ign.write_text(GITIGNORE)
    if step('git init -b main && git add -A && git commit -m "Initial commit"'):
        for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "Initial commit"]):
            r = git(*args, cwd=LIVE_ROOT)
            if r.returncode:
                fail(f"git {args[0]} failed: {(r.stderr or r.stdout).strip()}")
                break

if a.github_create:
    vis = "--public" if a.public else "--private"
    if step(f"gh repo create {create_repo} {vis} --source . --remote origin --push"):
        r = gh("repo", "create", create_repo, vis, "--source", LIVE_ROOT, "--remote", "origin", "--push")
        if r.returncode:
            fail(f"gh repo create failed: {r.stderr.strip()}")
    if ok:
        gh_paths_add = create_repo

if a.github_rename:
    if not gh_repo:
        warnings.append("--github-rename: origin is not a GitHub remote, skipped")
    elif m.group(2) == new_base:
        print(f"  GitHub repo already named {new_base}")
    else:
        new_gh_repo = f"{m.group(1)}/{new_base}"
        if step(f"gh repo rename {gh_repo} -> {new_gh_repo}, update origin URL"):
            r = gh("repo", "rename", new_base, "-R", gh_repo, "--yes")
            if r.returncode:
                fail(f"gh repo rename failed: {r.stderr.strip()}")
            else:
                url = re.sub(r"(github\.com[:/][^/]+/)" + re.escape(m.group(2)) + r"(\.git)?/?$",
                             lambda x: x.group(1) + new_base + (x.group(2) or ""), remote_url)
                git("remote", "set-url", "origin", url, cwd=LIVE_ROOT)
        if not ok:
            new_gh_repo = None
elif gh_repo and m.group(2) != new_base and not (a.github_delete or a.git_remove):
    print(f"  note: GitHub repo is {gh_repo}; pass --github-rename to rename it to {new_base} too")

# ---------------------------------------------------------------- 3. ~/.claude.json
print("3. ~/.claude.json (trust, local MCP servers, allowedTools, githubRepoPaths)")
cfg_paths = set()
if CLAUDE_JSON.exists():
    cfg = json.loads(CLAUDE_JSON.read_text())
    before = json.dumps(cfg, sort_keys=True)
    projs = cfg.get("projects", {})
    for k in list(projs):
        nk = remap(k)
        if nk != k:
            moved = projs.pop(k)
            if nk in projs:  # stale entry for the target path: merge, the moved one wins unless empty
                merged = dict(projs[nk])
                for key, val in moved.items():
                    if isinstance(val, dict) and isinstance(merged.get(key), dict):
                        merged[key] = {**merged[key], **val}
                    elif val not in (None, "", [], {}) or key not in merged:
                        merged[key] = val
                moved = merged
                log(f"projects key {k} -> {nk} (merged with the existing entry for {nk})")
            else:
                log(f"projects key {k} -> {nk}")
            projs[nk] = moved
    grp = cfg.get("githubRepoPaths", {})
    if new_gh_repo and gh_repo in grp:
        log(f"githubRepoPaths key {gh_repo} -> {new_gh_repo}")
        grp[new_gh_repo] = grp.pop(gh_repo)
    if gh_paths_drop and gh_paths_drop in grp:
        log(f"githubRepoPaths: unlink {gh_paths_drop} from this project")
        rest = [p for p in grp[gh_paths_drop] if p not in (OLD, NEW)]
        if rest:
            grp[gh_paths_drop] = rest
        else:
            del grp[gh_paths_drop]
    if gh_paths_add:
        log(f"githubRepoPaths: link {gh_paths_add} -> {NEW}")
        lst = cfg.setdefault("githubRepoPaths", {}).setdefault(gh_paths_add, [])
        if NEW not in lst:
            lst.append(NEW)

    def walk(v):
        if isinstance(v, str):
            return sub_paths(v)
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, dict):
            return {k: walk(x) for k, x in v.items()}
        return v
    pre_walk = json.dumps(cfg, sort_keys=True)
    cfg = walk(cfg)  # githubRepoPaths lists, mcpServers args/env, etc.
    after = json.dumps(cfg, sort_keys=True)
    if after != before:
        if after != pre_walk and not any("projects key" in x for x in actions):
            log("rewrite path strings in ~/.claude.json")
        if APPLY:
            write_text(CLAUDE_JSON, json.dumps(cfg, indent=2, ensure_ascii=False))
    cfg_paths = {p for p in cfg.get("projects", {}) if os.path.isdir(remap(p)) or os.path.isdir(p)}
else:
    print("  no ~/.claude.json")

if not MOVING:  # git/GitHub-only run: nothing else is keyed by a changed path
    finish()

# ---------------------------------------------------------------- 4. sessions + memory dirs
print("4. ~/.claude/projects (session transcripts, auto memory)")
CWD_RX = re.compile(r'"cwd":"([^"]+)"')


def dir_cwd(d):
    for f in sorted(d.glob("*.jsonl")):
        try:
            with open(f) as fh:
                for i, line in enumerate(fh):
                    mm = CWD_RX.search(line)
                    if mm:
                        return mm.group(1)
                    if i > 200:
                        break
        except OSError:
            pass
    return None


eo = enc(OLD)
moved_dirs = []
for d in sorted(PROJECTS.iterdir()) if PROJECTS.is_dir() else []:
    if not d.is_dir():
        continue
    name = d.name
    if name == eo:
        ok = True
    elif name.startswith(eo + "-"):
        c = dir_cwd(d)
        # encoding is lossy (old/x and old-x look the same): confirm by real cwd
        ok = (c is not None and remap(c) != c) or (c is None and any(enc(p) == name and remap(p) != p for p in cfg_paths))
    else:
        c = dir_cwd(d)
        if c and remap(c) != c:
            warnings.append(f"{d} holds sessions for {c} but its name isn't the plain encoding "
                            "(long path?) — move it by hand to the encoding of the new path")
        ok = False
    if not ok:
        continue
    target = PROJECTS / (enc(NEW) + name[len(eo):])
    moved_dirs.append(target if APPLY else d)
    if target.exists():
        log(f"merge {d.name}/ into existing {target.name}/")
        if APPLY:
            for item in d.iterdir():
                dst = target / item.name
                if dst.exists():
                    if item.is_dir():
                        for sub in item.rglob("*"):
                            sd = dst / sub.relative_to(item)
                            if sub.is_file() and not sd.exists():
                                sd.parent.mkdir(parents=True, exist_ok=True)
                                shutil.move(str(sub), sd)
                            elif sub.is_file():
                                warnings.append(f"conflict kept both: {sd} (old copy left in {d})")
                    else:
                        warnings.append(f"conflict: {dst} exists, old copy left in {d}")
                else:
                    shutil.move(str(item), dst)
            try:
                shutil.rmtree(d) if not any(p.is_file() for p in d.rglob("*")) else None
            except OSError:
                pass
    else:
        log(f"mv {d.name}/ -> {target.name}/")
        if APPLY:
            os.rename(d, target)

CWD_FIELD = re.compile(r'"cwd":"' + re.escape(OLD) + r'(?=[/"])')
for d in moved_dirs:
    n = 0
    for f in d.glob("*.jsonl"):
        try:
            src = f.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        out = CWD_FIELD.sub('"cwd":"' + NEW, src)
        if out != src:
            n += 1
            if APPLY:
                tmp = Path(str(f) + ".rename-tmp")  # transcripts are big; no backup copy, change is the cwd field only
                tmp.write_text(out)
                os.replace(tmp, f)
    if n:
        log(f"update cwd field in {n} transcript(s) of {d.name}/")
if not moved_dirs:
    print("  no session/memory dirs for this path")

# memories of every project may mention the path
for mem in PROJECTS.glob("*/memory") if PROJECTS.is_dir() else []:
    rewrite_tree(mem, {".md"})

# ---------------------------------------------------------------- 5. prompt history
print("5. ~/.claude/history.jsonl (up-arrow prompt history)")
H = CLAUDE / "history.jsonl"
if H.exists():
    lines, n = [], 0
    for line in H.read_text().splitlines(keepends=True):
        try:
            o = json.loads(line)
            if isinstance(o, dict) and remap(o.get("project", "")) != o.get("project", ""):
                o["project"] = remap(o["project"])
                line = json.dumps(o, ensure_ascii=False) + "\n"
                n += 1
        except json.JSONDecodeError:
            pass
        lines.append(line)
    if n:
        log(f"remap project field in {n} history line(s)")
        if APPLY:
            write_text(H, "".join(lines))

# ---------------------------------------------------------------- 6. absolute paths in config
print("6. Absolute paths in settings / hooks / CLAUDE.md / skills / commands / agents")
for f in ["settings.json", "settings.local.json", "CLAUDE.md", "keybindings.json"]:
    rewrite_file(CLAUDE / f, f"~/.claude/{f}")
for sub in ["skills", "commands", "agents"]:
    rewrite_tree(CLAUDE / sub)
# the renamed project itself: whole .claude/ plus root config files
rewrite_tree(Path(LIVE_ROOT) / ".claude")
for f in [".mcp.json", "CLAUDE.md", "CLAUDE.local.md"]:
    rewrite_file(Path(LIVE_ROOT) / f)
# other known projects may point at it (additionalDirectories, hooks, @imports, mcp args)
for p in sorted(cfg_paths):
    p = p if os.path.isdir(p) else remap(p)
    if remap(p) != p or p == LIVE_ROOT:
        continue
    for f in [".claude/settings.json", ".claude/settings.local.json", ".mcp.json", "CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md"]:
        rewrite_file(Path(p) / f)

# ---------------------------------------------------------------- 7. report-only scan of project files
print("7. Other files in the project that still contain the old absolute path (not changed)")
SKIP = {".git", "node_modules", ".venv", "venv", "dist", "build", ".next", "__pycache__", ".claude", "Pods", "DerivedData"}
hits = []
for root, dirs, files in os.walk(LIVE_ROOT):
    dirs[:] = [x for x in dirs if x not in SKIP]
    for fn in files:
        p = os.path.join(root, fn)
        if fn in (".mcp.json", "CLAUDE.md", "CLAUDE.local.md") and root == LIVE_ROOT:
            continue
        try:
            if os.path.getsize(p) > 1_000_000:
                continue
            with open(p, errors="strict") as fh:
                t = fh.read()
        except (UnicodeDecodeError, OSError):
            continue
        if any(rx.search(t) for rx, _ in PAIRS):
            hits.append(os.path.relpath(p, LIVE_ROOT))
for h in hits[:40]:
    print(f"  ! {h}")
if len(hits) > 40:
    print(f"  ... and {len(hits) - 40} more")
if not hits:
    print("  none")

# ---------------------------------------------------------------- summary
finish()
