"""ffmpeg helper: extract one high-quality JPG frame per (timestamp, slug) pair.

Each pair is encoded as 'SECONDS:slug' (e.g. '22:persona-coach-selection').
Slugs become the output filenames. The output dir is created if missing.

Usage:
    python extract_frames.py <video_path> <out_dir> 22:persona-coach 198:loader 215:roadmap

Requires ffmpeg on PATH.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video_path")
    ap.add_argument("out_dir")
    ap.add_argument("pairs", nargs="+",
                    help="Each pair is 'SECONDS:slug' — e.g. 22:persona-coach")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        print("ERROR: ffmpeg not on PATH", file=sys.stderr)
        return 2

    video_path = Path(args.video_path)
    if not video_path.exists():
        print(f"ERROR: {video_path} does not exist", file=sys.stderr)
        return 3

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for raw in args.pairs:
        if ":" not in raw:
            print(f"WARN: skipping malformed pair '{raw}' (expected SECONDS:slug)", file=sys.stderr)
            continue
        sec_str, slug = raw.split(":", 1)
        try:
            sec = int(sec_str)
        except ValueError:
            print(f"WARN: skipping pair '{raw}' — '{sec_str}' is not an integer", file=sys.stderr)
            continue
        out_path = out_dir / f"{slug}.jpg"
        cmd = [
            "ffmpeg", "-y", "-ss", str(sec),
            "-i", str(video_path),
            "-frames:v", "1", "-q:v", "2",
            str(out_path),
            "-loglevel", "error",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"FAIL  {raw} -> {out_path}: {result.stderr.strip()}", file=sys.stderr)
            continue
        print(f"OK    {sec:>4}s  {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
