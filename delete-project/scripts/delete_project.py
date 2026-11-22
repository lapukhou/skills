#!/usr/bin/env python3
"""Delete a project folder and every piece of Claude Code state keyed by its path.

Usage:
  delete_project.py PATH [flags]            # dry run: print the plan
  delete_project.py PATH [flags] --apply    # do it
  delete_project.py --scan                  # list recorded paths whose folder is gone (read-only)
  --permanent         rm -rf instead of moving to ~/.Trash (folder, sessions, memory)
  --github-delete --confirm-delete OWNER/REPO   also delete the origin repo on GitHub (irreversible)
  --include-nested     allow PATH to contain other known Claude Code projects (deletes them too)
  --force-running      proceed even if a live Claude session runs inside PATH

PATH may already be gone from disk: then only Claude Code's leftovers are cleaned.
~/.claude.json and ~/.claude/history.jsonl are edited in place, without backups.
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HOME = Path.home()
CLAUDE = HOME / ".claude"
CLAUDE_JSON = HOME / ".claude.json"
PROJECTS = CLAUDE / "projects"
TS = time.strftime("%Y%m%d-%H%M%S")
# ~/.claude subdirs whose entries are named by session id
SESSION_DIRS = ["file-history", "session-env", "tasks", "todos", "debug", "shell-snapshots"]
CWD_RX = re.compile(r'"cwd":"([^"]+)"')


def enc(p):  # Claude Code's ~/.claude/projects/<dir> naming
    return re.sub(r"[^A-Za-z0-9]", "-", p)


def _under(p, root):
    return p == root or p.startswith(root + "/")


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


def path_state(p):
    """'ok', 'missing', 'unmounted' (volume not attached) or 'inaccessible' (EPERM/TCC)."""
    vol = re.match(r"/Volumes/[^/]+", p)
    if vol and not os.path.isdir(vol.group(0)):
        return "unmounted"
    try:
        os.lstat(p)
        return "ok"
    except (FileNotFoundError, NotADirectoryError):
        return "missing"
    except OSError:
        return "inaccessible"


# ---------------------------------------------------------------- --scan (read-only)
def scan():
    cfg = json.loads(CLAUDE_JSON.read_text()) if CLAUDE_JSON.exists() else {}
    keys = cfg.get("projects", {})
    info = {}

    def rec(p):
        return info.setdefault(p, {"claude.json": 0, "dirs": 0, "sessions": 0, "memory": False,
                                   "history": 0, "github": set(), "sub": 0, "nested": False})

    for k in keys:
        rec(k)["claude.json"] += 1
    for repo, paths in cfg.get("githubRepoPaths", {}).items():
        for p in paths:
            rec(p)["github"].add(repo)
    H = CLAUDE / "history.jsonl"
    if H.exists():
        with open(H) as fh:
            for line in fh:
                try:
                    o = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(o, dict) and isinstance(o.get("project"), str) and o["project"].startswith("/"):
                    rec(o["project"])["history"] += 1

    by_enc = {enc(p): p for p in info}
    unknown = []
    for d in sorted(PROJECTS.iterdir()) if PROJECTS.is_dir() else []:
        if not d.is_dir():
            continue
        n = len(list(d.glob("*.jsonl")))
        mem = (d / "memory").is_dir()
        p = dir_cwd(d) or by_enc.get(d.name)  # memory-only dirs have no transcript to read cwd from
        if p is None:
            unknown.append(f"~/.claude/projects/{d.name}/  ("
                           + (", ".join(x for x in [f"{n} session(s)" if n else "", "memory" if mem else ""] if x)
                              or "empty") + ")")
            continue
        r = rec(p)
        r["dirs"] += 1
        r["sessions"] += n
        r["memory"] |= mem

    orphans, skipped = {}, []
    for p in sorted(info):
        s = path_state(p)
        if s == "missing":
            orphans[p] = info[p]
        elif s != "ok":
            skipped.append(f"{p}  ({'volume not mounted' if s == 'unmounted' else 'not accessible'})")

    # fold a missing subpath into a missing recorded ancestor (sorted: ancestors come first)
    roots = {}
    for p, r in orphans.items():
        root = next((q for q in roots if _under(p, q)), None)
        if root is None:
            roots[p] = r
            continue
        t = roots[root]
        for f in ("claude.json", "dirs", "sessions", "history"):
            t[f] += r[f]
        t["memory"] |= r["memory"]
        t["github"] |= r["github"]
        t["sub"] += 1
        # delete_project.py refuses a non-project PATH that holds known projects
        if root not in keys and r["claude.json"]:
            t["nested"] = True

    def detail(r):
        parts = []
        if r["claude.json"]:
            parts.append(f"claude.json: {r['claude.json']}")
        if r["dirs"]:
            parts.append(f"projects dir: {r['dirs']} ({r['sessions']} session(s){', memory' if r['memory'] else ''})")
        if r["history"]:
            parts.append(f"history: {r['history']}")
        if r["github"]:
            parts.append("github: " + ", ".join(sorted(r["github"])))
        return " · ".join(parts)

    print("SCAN: Claude Code state for folders that no longer exist (read-only)\n")
    print("Orphaned (folder gone, state left):")
    for p, r in roots.items():
        head = p + (f"  (+{r['sub']} subpath(s))" if r["sub"] else "") + ("  [needs --include-nested]" if r["nested"] else "")
        print(f"  - {head}\n      {detail(r)}")
    if not roots:
        print("  none")
    if unknown:
        print("\nSession dirs with unknown path (delete by hand if unneeded):")
        for u in unknown:
            print(f"  - {u}")
    if skipped:
        print("\nSkipped (not checked, never cleaned by --scan):")
        for s in skipped:
            print(f"  - {s}")
    print(f"\nFound {len(roots)} orphaned path(s), {len(unknown)} unknown session dir(s), {len(skipped)} skipped.")
    if roots:
        print('Clean one with:\n  delete_project.py "<path>"            # dry run\n'
              '  delete_project.py "<path>" --apply')


ap = argparse.ArgumentParser()
ap.add_argument("path", nargs="?")
ap.add_argument("--scan", action="store_true", help="list recorded paths whose folder is gone (read-only)")
ap.add_argument("--apply", action="store_true")
ap.add_argument("--permanent", action="store_true")
ap.add_argument("--github-delete", action="store_true")
ap.add_argument("--confirm-delete")
ap.add_argument("--include-nested", action="store_true")
ap.add_argument("--force-running", action="store_true")
a = ap.parse_args()

if a.scan:
    if a.path or a.apply or a.permanent or a.github_delete or a.confirm_delete or a.include_nested or a.force_running:
        ap.error("--scan takes no PATH and no other flags")
    scan()
    sys.exit(0)
if not a.path:
    ap.error("PATH is required (or use --scan)")

_p = os.path.expanduser(a.path)
if not os.path.isabs(_p):
    sys.exit(f"error: PATH must be a full path (absolute or ~/...), got {a.path!r}")
_p = os.path.normpath(_p)
P = os.path.join(os.path.realpath(os.path.dirname(_p)), os.path.basename(_p))
APPLY = a.apply
warnings, actions = [], []


def under(p):
    return _under(p, P)


def tilde(p):
    h = str(HOME)
    return "~" + p[len(h):] if p.startswith(h + "/") else None


REFS = [re.compile(re.escape(P) + r"(?![\w.-])")]
if tilde(P):
    REFS.append(re.compile(re.escape(tilde(P)) + r"(?![\w.-])"))


def log(msg):
    actions.append(msg)
    print(("  [apply] " if APPLY else "  [plan]  ") + msg)


def write_text(path, text):
    tmp = Path(str(path) + ".delete-tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def discard(path, label):
    """Move to ~/.Trash (default) or delete for good."""
    path = Path(path)
    if a.permanent:
        log(f"rm -rf {label}")
        if APPLY:
            shutil.rmtree(path) if path.is_dir() and not path.is_symlink() else path.unlink()
    else:
        dst = HOME / ".Trash" / f"{path.name} {TS}"
        log(f"move to Trash: {label}")
        if APPLY:
            dst.parent.mkdir(exist_ok=True)
            shutil.move(str(path), dst)


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True)


# ---------------------------------------------------------------- preflight
print(f"PATH: {P}\nmode: {'APPLY' if APPLY else 'DRY RUN'}{' (permanent)' if a.permanent else ' (to Trash)'}\n")
protected = {"/", str(HOME), str(CLAUDE), *(str(HOME / d) for d in
             ["Documents", "Desktop", "Downloads", "Library", "Applications", ".Trash", ".config"])}
if P in protected or str(HOME).startswith(P + "/") or under(str(CLAUDE)) or P.count("/") < 3:
    sys.exit(f"error: refusing to delete {P}")
exists = os.path.isdir(P)
if os.path.lexists(P) and not exists:
    sys.exit(f"error: {P} is not a directory")
if a.confirm_delete and not a.github_delete:
    sys.exit("error: --confirm-delete only applies to --github-delete")

cfg = json.loads(CLAUDE_JSON.read_text()) if CLAUDE_JSON.exists() else {}
known = [k for k in cfg.get("projects", {}) if under(k)]
# subdirs of a known project are part of it; a non-project container holding projects is not
nested = sorted(k for k in known if k != P) if P not in cfg.get("projects", {}) else []
if nested and not a.include_nested:
    sys.exit("error: PATH contains other Claude Code projects (pass --include-nested to delete them too):\n  "
             + "\n  ".join(nested))

live = []
for f in (CLAUDE / "sessions").glob("*.json"):
    try:
        s = json.loads(f.read_text())
        os.kill(int(s["pid"]), 0)
    except Exception:
        continue
    if under(s.get("cwd", "")):
        live.append(f"pid {s['pid']} ({s.get('name') or s.get('sessionId')}) cwd={s['cwd']}")
if live:
    print("Live Claude Code sessions inside the project:\n  " + "\n  ".join(live))
    if not a.force_running:
        sys.exit("error: exit those sessions first (or pass --force-running)")

# git: linked worktrees outside the project would be orphaned; a linked worktree itself needs a prune
gitp = Path(P) / ".git"
main_repo = None
remote_url = ""
if exists and gitp.exists():
    r = git("remote", "get-url", "origin", cwd=P)
    remote_url = r.stdout.strip() if r.returncode == 0 else ""
    if gitp.is_dir():
        outside = [l[9:] for l in git("worktree", "list", "--porcelain", cwd=P).stdout.splitlines()
                   if l.startswith("worktree ") and not under(os.path.realpath(l[9:]))]
        if outside:
            sys.exit("error: the repo has linked worktrees outside the project; remove them first "
                     "(git worktree remove <path>):\n  " + "\n  ".join(outside))
    else:
        common = git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=P).stdout.strip()
        main_repo = os.path.dirname(common) if common else None
m = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?/?$", remote_url)
gh_repo = f"{m.group(1)}/{m.group(2)}" if m else None
if a.github_delete:
    if not gh_repo:
        sys.exit("error: --github-delete: origin is not a GitHub repo (or the folder is already gone)")
    if a.confirm_delete != gh_repo:
        sys.exit(f"error: --github-delete is irreversible; confirm with --confirm-delete {gh_repo}")
    if not shutil.which("gh"):
        sys.exit("error: --github-delete needs the gh CLI")
    auth = gh("auth", "status", "--active", "--hostname", "github.com")
    if auth.returncode:
        sys.exit("error: gh is not logged in; run `gh auth login`")
    if "delete_repo" not in auth.stdout + auth.stderr:
        sys.exit("error: gh token lacks the delete_repo scope; run `gh auth refresh -h github.com -s delete_repo`")
elif gh_repo:
    print(f"note: origin is GitHub repo {gh_repo}; it stays (add --github-delete to remove it)\n")

# ---------------------------------------------------------------- 1. GitHub
if a.github_delete:
    print("1. GitHub")
    log(f"gh repo delete {gh_repo} (IRREVERSIBLE: code, issues, PRs, releases)")
    if APPLY:
        r = gh("repo", "delete", gh_repo, "--yes")
        if r.returncode:
            sys.exit(f"error: gh repo delete failed, nothing else was changed: {r.stderr.strip()}")

# ---------------------------------------------------------------- 2. folder
print("2. Project folder")
if exists:
    size = subprocess.run(["du", "-sh", P], capture_output=True, text=True).stdout.split("\t")[0]
    discard(P, f"{P} ({size})")
    if main_repo:
        log(f"git worktree prune in {main_repo}")
        if APPLY:
            git("worktree", "prune", cwd=main_repo)
else:
    print("  already gone from disk; cleaning Claude Code state only")

# ---------------------------------------------------------------- 3. sessions + memory
print("3. ~/.claude/projects (session transcripts, auto memory) + per-session state")
ep = enc(P)
session_ids = set()
proj_dirs = []
for d in sorted(PROJECTS.iterdir()) if PROJECTS.is_dir() else []:
    if not d.is_dir():
        continue
    c = dir_cwd(d)
    if d.name == ep:
        hit = True
    elif d.name.startswith(ep + "-"):  # lossy encoding: confirm by the real cwd
        hit = (c is not None and under(c)) or (c is None and any(enc(k) == d.name for k in known))
    else:
        hit = c is not None and under(c)
    if hit:
        proj_dirs.append(d)
        session_ids |= {f.stem for f in d.glob("*.jsonl")}
for d in proj_dirs:
    n = len(list(d.glob("*.jsonl")))
    discard(d, f"~/.claude/projects/{d.name}/ ({n} session(s){', memory' if (d / 'memory').exists() else ''})")
extra = 0
for sub in SESSION_DIRS:
    for e in (CLAUDE / sub).glob("*") if (CLAUDE / sub).is_dir() else []:
        if any(sid in e.name for sid in session_ids):
            extra += 1
            if APPLY:
                shutil.rmtree(e) if e.is_dir() and not e.is_symlink() else e.unlink()
if extra:
    log(f"delete {extra} per-session entr(ies) in ~/.claude/{{{','.join(SESSION_DIRS)}}}")
if not proj_dirs:
    print("  no session/memory dirs for this path")

# ---------------------------------------------------------------- 4. ~/.claude.json
print("4. ~/.claude.json (trust, local MCP servers, allowedTools, githubRepoPaths)")
if cfg:
    changed = False
    for k in known:
        log(f"remove projects entry {k}")
        del cfg["projects"][k]
        changed = True
    grp = cfg.get("githubRepoPaths", {})
    for repo in list(grp):
        rest = [p for p in grp[repo] if not under(p)]
        if rest != grp[repo]:
            log(f"githubRepoPaths: unlink {repo}")
            changed = True
            if rest:
                grp[repo] = rest
            else:
                del grp[repo]
    if changed and APPLY:
        write_text(CLAUDE_JSON, json.dumps(cfg, indent=2, ensure_ascii=False))

# ---------------------------------------------------------------- 5. prompt history
print("5. ~/.claude/history.jsonl (up-arrow prompt history)")
H = CLAUDE / "history.jsonl"
if H.exists():
    keep, n = [], 0
    for line in H.read_text().splitlines(keepends=True):
        try:
            o = json.loads(line)
            if isinstance(o, dict) and under(o.get("project", "")):
                n += 1
                continue
        except json.JSONDecodeError:
            pass
        keep.append(line)
    if n:
        log(f"remove {n} history line(s)")
        if APPLY:
            write_text(H, "".join(keep))

# ---------------------------------------------------------------- 6. dangling references (report only)
print("6. References to the path elsewhere (not changed; review by hand)")
cands = [CLAUDE / f for f in ["settings.json", "settings.local.json", "CLAUDE.md", "keybindings.json"]]
for sub in ["skills", "commands", "agents"]:
    if (CLAUDE / sub).is_dir():
        cands += [p for p in (CLAUDE / sub).rglob("*") if p.is_file() and p.suffix in (".md", ".json", ".sh", ".py")]
cands += [p for p in PROJECTS.glob("*/memory/*.md")] if PROJECTS.is_dir() else []
for k in cfg.get("projects", {}):
    for f in [".claude/settings.json", ".claude/settings.local.json", ".mcp.json", "CLAUDE.md", "CLAUDE.local.md"]:
        cands.append(Path(k) / f)
hits = []
for f in cands:
    try:
        if f.is_file() and f.stat().st_size < 2_000_000 and not under(str(f)) and f.parent not in proj_dirs \
                and not any(str(f).startswith(str(d) + "/") for d in proj_dirs):
            t = f.read_text()
            n = sum(len(rx.findall(t)) for rx in REFS)
            if n:
                hits.append(f"{f} ({n})")
    except (UnicodeDecodeError, OSError):
        pass
for h in hits:
    print(f"  ! {h}")
if not hits:
    print("  none")

# ---------------------------------------------------------------- summary
print()
for w in warnings:
    print(f"WARNING: {w}")
if APPLY:
    where = "deleted permanently" if a.permanent else f"moved to ~/.Trash (suffix ' {TS}')"
    print(f"\nDone: {len(actions)} action(s); folder/sessions {where}.")
else:
    print(f"\nDry run: {len(actions)} action(s) planned. Re-run with --apply to execute.")
