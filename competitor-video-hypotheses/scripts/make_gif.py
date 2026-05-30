"""Convert a video file (or a slice of one) to a GIF suitable for hypothesis `refs`.

Project rule (CLAUDE.md): never attach raw video files to a hypothesis `refs`. Always
convert animations / multi-screen sequences to GIF first.

Two-pass ffmpeg (palettegen + paletteuse) for good quality at small size. The
defaults (15 fps, 360 px wide) produce GIFs ~3-5× smaller than the source mp4
while still readable as a UI demo.

Usage:
    # Whole clip
    python make_gif.py source.mp4 out.gif

    # A slice (start + duration in seconds)
    python make_gif.py source.mp4 out.gif --ss 228 --t 9

    # Override defaults
    python make_gif.py source.mp4 out.gif --fps 12 --width 480
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="Source video (.mp4 / .mov / etc.)")
    ap.add_argument("out", help="Output .gif path")
    ap.add_argument("--ss", type=float, default=None,
                    help="Start time in seconds (omit for clip start)")
    ap.add_argument("--t", type=float, default=None,
                    help="Duration in seconds (omit for full clip from --ss)")
    ap.add_argument("--fps", type=int, default=15,
                    help="Output frame rate (default 15 — plenty for UI demos)")
    ap.add_argument("--width", type=int, default=360,
                    help="Output width in px, height auto (default 360)")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        print("ERROR: ffmpeg not on PATH", file=sys.stderr)
        return 2

    src = Path(args.source)
    if not src.exists():
        print(f"ERROR: {src} does not exist", file=sys.stderr)
        return 3

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Slice args go BEFORE -i for fast keyframe-aligned seek.
    seek = []
    if args.ss is not None:
        seek += ["-ss", str(args.ss)]
    if args.t is not None:
        seek += ["-t", str(args.t)]

    vf_chain = f"fps={args.fps},scale={args.width}:-1:flags=lanczos"

    with tempfile.TemporaryDirectory() as tmp:
        palette = Path(tmp) / "palette.png"

        # Pass 1 — palette generation. `stats_mode=diff` weights moving regions
        # higher, which keeps small details (CTA shine, animated highlights) crisp.
        cmd1 = ["ffmpeg", "-y", *seek, "-i", str(src),
                "-vf", f"{vf_chain},palettegen=stats_mode=diff",
                str(palette), "-loglevel", "error"]
        r1 = subprocess.run(cmd1, capture_output=True, text=True)
        if r1.returncode != 0:
            print(f"FAIL palettegen: {r1.stderr.strip()}", file=sys.stderr)
            return 4

        # Pass 2 — paletteuse with bayer dithering for smooth gradients.
        cmd2 = ["ffmpeg", "-y", *seek, "-i", str(src), "-i", str(palette),
                "-filter_complex",
                f"{vf_chain}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
                str(out), "-loglevel", "error"]
        r2 = subprocess.run(cmd2, capture_output=True, text=True)
        if r2.returncode != 0:
            print(f"FAIL paletteuse: {r2.stderr.strip()}", file=sys.stderr)
            return 5

    size = out.stat().st_size
    src_size = src.stat().st_size
    ratio = src_size / size if size else 0
    print(f"OK {out}  size={size:,} bytes  (source={src_size:,}, {ratio:.1f}x smaller)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
