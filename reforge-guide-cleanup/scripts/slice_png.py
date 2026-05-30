#!/usr/bin/env python3
"""Slice a guide's reference PNG into numbered top-to-bottom chunks.

The Reforge guide screenshots are very tall (often 25,000+ pixels). Tools that
read PNGs (including the Read tool in this skill) downsample huge images so far
that text becomes illegible. Slicing into ~2000 px chunks keeps each piece
readable at full resolution.

Usage:
    python3 slice_png.py <folder>          # e.g. "114" or absolute path
    python3 slice_png.py <folder> --height 2000

Output: <folder>/slices/01.png, 02.png, ... (zero-padded for lexical order).
Idempotent: overwrites the slices/ directory each run.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_SLICE_HEIGHT = 2000


def get_dims(png: Path) -> tuple[int, int]:
    out = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height", "-of", "json", str(png),
        ],
        check=True, capture_output=True, text=True,
    ).stdout
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"])


def slice_png(png: Path, out_dir: Path, slice_h: int) -> int:
    w, h = get_dims(png)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    n = (h + slice_h - 1) // slice_h
    pad = max(2, len(str(n)))
    print(f"PNG: {png.name} ({w}×{h}) → {n} slices of up to {slice_h}px tall")

    for i in range(n):
        y = i * slice_h
        sh = min(slice_h, h - y)
        out = out_dir / f"{str(i + 1).zfill(pad)}.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(png),
                "-vf", f"crop={w}:{sh}:0:{y}",
                str(out),
            ],
            check=True,
        )
        print(f"  {out.name}  y={y}..{y + sh}")

    return n


def resolve_folder(arg: str, root: Path) -> Path:
    p = Path(arg)
    if not p.is_absolute():
        p = root / arg
    p = p.resolve()
    if not p.is_dir():
        sys.exit(f"Not a directory: {p}")
    return p


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", help='Folder name (e.g. "114") or absolute path')
    ap.add_argument(
        "--height", type=int, default=DEFAULT_SLICE_HEIGHT,
        help=f"Slice height in pixels (default {DEFAULT_SLICE_HEIGHT})",
    )
    ap.add_argument("--root", help="Project root (default: cwd)")
    args = ap.parse_args()

    root = Path(args.root).resolve() if args.root else Path.cwd().resolve()
    folder = resolve_folder(args.folder, root)

    png = folder / f"{folder.name}.png"
    if not png.exists():
        sys.exit(f"PNG not found: {png}")

    out_dir = folder / "slices"
    n = slice_png(png, out_dir, args.height)
    print(f"\nDone. Read these top-to-bottom: {out_dir}/01.png … {out_dir}/{str(n).zfill(max(2, len(str(n))))}.png")


if __name__ == "__main__":
    main()
