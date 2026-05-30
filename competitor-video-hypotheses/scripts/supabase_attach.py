"""Upload screenshots to Supabase Storage and merge them into a row's `refs` JSONB.

Replaces the Baserow REST upload + PATCH dance. Each spec is
`UUID:LOCAL_PATH:VISIBLE_NAME`. Multiple specs for the same UUID merge into one
UPDATE.

Usage:
    python supabase_attach.py <project_root> \\
        7854036e-4508-42ab-b6d0-e1484ce700f6:/path/img1.jpg:'coach selection card' \\
        7854036e-4508-42ab-b6d0-e1484ce700f6:/path/img2.jpg:'main paywall'

Env (loaded from <project_root>/.env and .env.local):
    SUPABASE_URL                — https://<ref>.supabase.co
    SUPABASE_SERVICE_ROLE_KEY   — service_role key (bypasses RLS for storage + DB)

The script is hard-coded to platform='ios' (this script lives in the iOS
competitor-video skill — see `competitor-funnel-analysis` for the web side).
Path convention: ios/<uuid>/<sanitized_filename>.
"""
from __future__ import annotations

import argparse
import mimetypes
import sys
from collections import defaultdict
from pathlib import Path

from supabase import create_client

BUCKET = "hyp-refs"
PLATFORM = "ios"


def load_env(project_root: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for fname in (".env", ".env.local"):
        p = project_root / fname
        if not p.exists():
            continue
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
        if k not in env:
            sys.exit(f"missing env var: {k} (looked in {project_root}/.env and .env.local)")
    return env


def parse_spec(spec: str) -> tuple[str, Path, str]:
    """UUID:LOCAL_PATH:VISIBLE_NAME — path may contain colons."""
    first = spec.find(":")
    last = spec.rfind(":")
    if first < 0 or first == last:
        raise ValueError(f"bad spec {spec!r} — expected UUID:LOCAL_PATH:VISIBLE_NAME")
    return spec[:first], Path(spec[first + 1:last]), spec[last + 1:]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project_root")
    ap.add_argument("specs", nargs="+", help="UUID:LOCAL_PATH:VISIBLE_NAME")
    ap.add_argument("--no-merge", action="store_true",
                    help="Replace each row's refs instead of appending.")
    args = ap.parse_args()

    project_root = Path(args.project_root)
    env = load_env(project_root)
    sb = create_client(env["SUPABASE_URL"], env["SUPABASE_SERVICE_ROLE_KEY"])

    grouped: dict[str, list[tuple[Path, str]]] = defaultdict(list)
    for raw in args.specs:
        uuid, path, visible = parse_spec(raw)
        if not path.exists():
            print(f"ERROR: file not found: {path}", file=sys.stderr)
            return 4
        grouped[uuid].append((path, visible))

    for uuid, items in grouped.items():
        # Optionally fetch existing refs to merge.
        existing: list[dict] = []
        if not args.no_merge:
            res = sb.table("hypotheses").select("refs,title").eq("id", uuid).single().execute()
            existing = res.data.get("refs") or []
            title = res.data.get("title", "<no title>")
        else:
            title = "<replace mode>"

        new_refs = list(existing)
        for path, visible in items:
            mime, _ = mimetypes.guess_type(path.name)
            mime = mime or "application/octet-stream"
            storage_path = f"{PLATFORM}/{uuid}/{path.name}"
            print(f"  upload {path.name} -> {storage_path}", file=sys.stderr)
            sb.storage.from_(BUCKET).upload(
                storage_path, path.read_bytes(),
                {"content-type": mime, "x-upsert": "true"},
            )
            new_refs.append({
                "path": storage_path,
                "name": visible,
                "mime": mime,
                "size": path.stat().st_size,
            })

        print(
            f"UPDATE {uuid} refs={len(new_refs)} "
            f"({len(existing)} existing + {len(items)} new)",
            file=sys.stderr,
        )
        sb.table("hypotheses").update({"refs": new_refs}).eq("id", uuid).execute()
        print(f"OK {uuid} '{title}' -> refs={len(new_refs)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
