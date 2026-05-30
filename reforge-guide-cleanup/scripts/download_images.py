#!/usr/bin/env python3
"""Download guide images from a folder's <N>.txt URL list into <project_root>/images/.

Usage:
    python3 download_images.py <folder>          # one folder (e.g. "114" or absolute path)
    python3 download_images.py --all             # every folder mentioned in toc.md
    python3 download_images.py --root <path> ... # override project root (default: cwd)

Idempotent: skips files that already exist.
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from pathlib import Path
from urllib.error import URLError, HTTPError


def project_root_from_arg(root_arg: str | None) -> Path:
    return Path(root_arg).resolve() if root_arg else Path.cwd().resolve()


def folders_from_toc(root: Path) -> list[Path]:
    toc = root / "toc.md"
    if not toc.exists():
        sys.exit(f"toc.md not found at {toc}")
    folder_nums = re.findall(r"\((\d+)\)", toc.read_text())
    return [root / n for n in folder_nums if (root / n).is_dir()]


def resolve_folder(arg: str, root: Path) -> Path:
    p = Path(arg)
    if not p.is_absolute():
        p = root / arg
    p = p.resolve()
    if not p.is_dir():
        sys.exit(f"Not a directory: {p}")
    return p


def download_one(url: str, dest: Path) -> str:
    if dest.exists() and dest.stat().st_size > 0:
        return "skip (exists)"
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "reforge-guide-cleanup/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r, dest.open("wb") as f:
            f.write(r.read())
        return f"ok ({dest.stat().st_size} bytes)"
    except (URLError, HTTPError) as e:
        return f"FAIL: {e}"


def process_folder(folder: Path, images_dir: Path) -> tuple[int, int, int]:
    """Returns (downloaded, skipped, failed)."""
    txt = folder / f"{folder.name}.txt"
    if not txt.exists():
        print(f"[{folder.name}] no {folder.name}.txt — skipping (guide has no images)")
        return (0, 0, 0)
    urls = [u.strip() for u in txt.read_text().splitlines() if u.strip()]
    if not urls:
        print(f"[{folder.name}] {txt.name} is empty — nothing to download")
        return (0, 0, 0)
    print(f"[{folder.name}] {len(urls)} image(s) to process")
    dl = sk = fl = 0
    for url in urls:
        filename = url.rsplit("/", 1)[-1]
        dest = images_dir / filename
        status = download_one(url, dest)
        print(f"  {filename}: {status}")
        if status.startswith("ok"):
            dl += 1
        elif status.startswith("skip"):
            sk += 1
        else:
            fl += 1
    return (dl, sk, fl)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("folder", nargs="?", help='Folder name (e.g. "114") or absolute path')
    g.add_argument("--all", action="store_true", help="Process every folder listed in toc.md")
    ap.add_argument("--root", help="Project root (default: current working dir)")
    args = ap.parse_args()

    root = project_root_from_arg(args.root)
    images_dir = root / "images"

    if args.all:
        folders = folders_from_toc(root)
        if not folders:
            sys.exit("No guide folders found via toc.md")
    else:
        folders = [resolve_folder(args.folder, root)]

    totals = [0, 0, 0]
    for folder in folders:
        d, s, f = process_folder(folder, images_dir)
        totals[0] += d
        totals[1] += s
        totals[2] += f

    print(f"\nDone. downloaded={totals[0]} skipped={totals[1]} failed={totals[2]}")
    print(f"Images dir: {images_dir}")
    if totals[2]:
        sys.exit(1)


if __name__ == "__main__":
    main()
