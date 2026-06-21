#!/usr/bin/env python3
"""
Extract the SETTLED screens from an app screen-recording.

Naive "sample at N fps + perceptual-hash dedup" has two failure modes:
  - it keeps the FIRST frame of each cluster, which is usually mid-animation
    (a half-slid transition, a spinner, a button still fading in);
  - a coarse phash collapses screens that share a layout (e.g. dark background
    + centered hero + bottom button all look alike), silently dropping whole
    screens.

This script instead finds moments of REST:

  1. Densely sample low-res frames (default 12 fps).
  2. Measure inter-frame MOTION = mean abs grayscale diff (catches layout
     change, ignores subtle in-screen animation).
  3. Find "stable runs": consecutive frames with motion below a threshold for
     >= min-still seconds. Transitions / loaders / button-fades are high-motion
     and never settle, so they are excluded by construction.
  4. Pick each run's representative from its MOST stationary frame (settled
     state: buttons fully shown, loaders done) — not the first frame.
  5. Drop representatives that are near-UNIFORM (a blank/dimmed transition: a
     sheet mid-present, a dark-over-dark cross-fade that momentarily settles
     below the motion threshold). A real screen carries visual detail; a blank
     one has grayscale stddev below --min-detail, so it is rejected.
  6. Dedup temporally-adjacent near-identical runs (one screen split by a
     mid-screen animation) at the generous --dedup threshold, THEN collapse
     GLOBAL exact-revisits (the same screen shown again later in the recording —
     navigated back home, reopened a tab) at the tight --global-dedup threshold.
     Both use phash hash_size=16 (256-bit, discriminates text/pose); the tight
     global pass merges only near-identical frames, so distinct screens that
     merely share a template stay separate.
  7. Grab the full-res frame at each timestamp and write:
       <name>_screens/screen_NN__tSS.S__durX.Xs.png   (name carries t + duration)
       <name>_screens/manifest.csv
       <name>_screens/contactsheet.png                (labeled, for curation)

Usage:
    python3 extract_screens.py recording.mp4
    python3 extract_screens.py recording.mov --fps 12 --still 3.5 --min-still 0.33 --dedup 12 --global-dedup 6 --min-detail 6 --keep-brief

Requires: ffmpeg + ffprobe on PATH, and `pip install Pillow imagehash`.
"""
import os, sys, csv, glob, shutil, argparse, subprocess, tempfile
from PIL import Image, ImageChops, ImageStat, ImageDraw
import imagehash


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def extract_screens(video, fps, still_thresh, min_still_s, dedup_thr, global_thr, min_detail, analyze_w, keep_brief):
    name = os.path.splitext(os.path.basename(video))[0]
    out_dir = f"{name}_screens"
    os.makedirs(out_dir, exist_ok=True)
    # Clear prior outputs: the filename encodes t/dur, so a re-run that picks a
    # slightly different representative would otherwise leave the old still behind
    # as an orphan (not in the new manifest) and pollute the set across runs.
    for old in glob.glob(os.path.join(out_dir, "screen_*.png")):
        os.remove(old)
    for old in ("manifest.csv", "contactsheet.png"):
        p = os.path.join(out_dir, old)
        if os.path.exists(p):
            os.remove(p)
    shutil.rmtree(os.path.join(out_dir, "brief"), ignore_errors=True)
    min_still = max(2, round(min_still_s * fps))

    tmp = tempfile.mkdtemp(prefix="screens_")
    print(f"Analyzing motion: {video}  @ {fps} fps")
    # 1. dense low-res sample for motion analysis (cheap; full-res grabbed later)
    run(["ffmpeg", "-y", "-i", video, "-vf", f"fps={fps},scale={analyze_w}:-2",
         os.path.join(tmp, "a_%05d.png")])
    frames = sorted(f for f in os.listdir(tmp) if f.startswith("a_"))
    n = len(frames)
    if n == 0:
        sys.exit("No frames extracted — is the file a valid video?")
    print(f"    frames analyzed: {n}")

    # 2. inter-frame motion (0..255)
    motion = [0.0] * n
    prev = None
    for i, f in enumerate(frames):
        img = Image.open(os.path.join(tmp, f)).convert("L")
        if prev is not None:
            motion[i] = ImageStat.Stat(ImageChops.difference(prev, img)).mean[0]
        prev = img

    # 3. stable runs: contiguous stretches with motion < threshold, lasting >= min_still.
    #    Shorter sub-threshold stretches are "brief stills" — kept aside for review
    #    so a screen flashed too quickly is reported rather than silently lost.
    runs, brief = [], []
    i = 0
    while i < n:
        if motion[i] < still_thresh:
            j = i
            while j < n and motion[j] < still_thresh:
                j += 1
            seg = (i, j - 1, j - i)
            (runs if (j - i) >= min_still else brief).append(seg)
            i = j
        else:
            i += 1
    print(f"    stable runs: {len(runs)}  (brief flashes set aside: {len(brief)})")

    # 4. representative = most stationary frame in the run (minimum local motion).
    #    phash hash_size=16 captures text/pose, not just the coarse blob layout —
    #    otherwise same-template screens collapse into one.
    def settled_idx(a, b):
        return min(range(a, b + 1), key=lambda k: motion[k] + (motion[k + 1] if k + 1 < n else 0))

    # 4b. reject near-UNIFORM representatives: a blank/dimmed transition (sheet
    #     mid-present, dark-over-dark fade) can settle the motion signal but is
    #     not a real screen — its grayscale stddev is far below any content
    #     screen. Report rejections; never drop silently.
    reps, blanks = [], []
    for a, b, length in runs:
        k = settled_idx(a, b)
        img = Image.open(os.path.join(tmp, frames[k]))
        detail = ImageStat.Stat(img.convert("L")).stddev[0]
        rep = {"t": k / fps, "dur": length / fps,
               "phash": imagehash.phash(img, hash_size=16), "detail": detail}
        (blanks if detail < min_detail else reps).append(rep)
    if blanks:
        print(f"    near-blank transitions rejected: {len(blanks)} "
              f"(detail < {min_detail})")

    # 5a. collapse ADJACENT near-identical runs (one screen split by an in-screen
    #     animation) at the generous threshold. Distinct sequential screens stay
    #     separate because the merge is temporally adjacent only.
    reps.sort(key=lambda r: r["t"])
    kept = []
    for r in reps:
        if kept and (r["phash"] - kept[-1]["phash"]) <= dedup_thr:
            if r["dur"] > kept[-1]["dur"]:
                kept[-1] = r          # keep the more-settled (longer) instance
        else:
            kept.append(r)

    # 5b. collapse GLOBAL exact-revisits — the same screen shown again later in
    #     the recording (back to home, reopened tab). TIGHT threshold so only
    #     near-identical frames merge; screens sharing a template differ by more
    #     and stay separate. First occurrence (earliest in the flow) is kept.
    if global_thr and global_thr > 0:
        unique = []
        for r in kept:
            if any((r["phash"] - u["phash"]) <= global_thr for u in unique):
                continue
            unique.append(r)
        if len(unique) < len(kept):
            print(f"    global exact-revisits removed: {len(kept) - len(unique)}")
        kept = unique
    print(f"    unique settled screens: {len(kept)}")

    # 6. full-res grab + manifest
    def grab(t, path):
        run(["ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-q:v", "2", path])

    manifest = []
    for n_i, r in enumerate(kept, 1):
        fn = f"screen_{n_i:02d}__t{r['t']:05.1f}__dur{r['dur']:.1f}s.png"
        grab(r["t"], os.path.join(out_dir, fn))
        manifest.append({"n": n_i, "file": fn, "t_sec": round(r["t"], 2),
                         "dur_sec": round(r["dur"], 2), "phash": str(r["phash"])})

    with open(os.path.join(out_dir, "manifest.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["n", "file", "t_sec", "dur_sec", "phash"])
        w.writeheader(); w.writerows(manifest)

    build_contact_sheet(out_dir, manifest, "contactsheet.png", cols=8)

    # optional: dump brief flashes so a quickly-shown screen can be reviewed
    if keep_brief and brief:
        bdir = os.path.join(out_dir, "brief")
        os.makedirs(bdir, exist_ok=True)
        bman = []
        for n_i, (a, b, length) in enumerate(brief, 1):
            k = settled_idx(a, b)
            t = k / fps
            fn = f"brief_{n_i:02d}__t{t:05.1f}__dur{length / fps:.2f}s.png"
            grab(t, os.path.join(bdir, fn))
            bman.append({"n": n_i, "file": os.path.join("brief", fn),
                         "t_sec": round(t, 2), "dur_sec": round(length / fps, 2), "phash": ""})
        build_contact_sheet(out_dir, bman, "brief/contactsheet.png", cols=8, base=out_dir)
        print(f"    brief flashes saved for review: {len(brief)} -> {bdir}/")

    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Done -> {out_dir}/  ({len(kept)} screens, manifest.csv, contactsheet.png)")
    if brief and not keep_brief:
        ts = ", ".join(f"{a / fps:.0f}s" for a, _, _ in brief[:12])
        print(f"Note: {len(brief)} brief sub-{min_still_s}s flashes were dropped "
              f"(around {ts}{'…' if len(brief) > 12 else ''}). "
              f"Re-run with --keep-brief if a real screen was shown that quickly.")
    if blanks:
        bts = ", ".join(f"{b['t']:.0f}s" for b in blanks[:12])
        print(f"Note: {len(blanks)} near-blank transition frame(s) rejected "
              f"(around {bts}{'…' if len(blanks) > 12 else ''}). "
              f"Lower --min-detail (0 disables) if a real, very sparse screen was dropped.")
    return out_dir, manifest


def build_contact_sheet(out_dir, manifest, rel_path, cols=8, thumb_w=200, base=None):
    if not manifest:
        return
    base = base or out_dir
    thumbs = []
    for m in manifest:
        im = Image.open(os.path.join(base, m["file"])).convert("RGB")
        h = int(thumb_w * im.height / im.width)
        im = im.resize((thumb_w, h))
        canvas = Image.new("RGB", (thumb_w, h + 26), (40, 40, 46))
        canvas.paste(im, (0, 26))
        ImageDraw.Draw(canvas).text((6, 7), f"#{m['n']:02d}  t={m['t_sec']:.0f}s  {m['dur_sec']:.1f}s",
                                    fill=(230, 230, 230))
        thumbs.append(canvas)
    tw, th = thumbs[0].size
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + 8) + 8), (21, 23, 28))
    for i, t in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(t, (8 + c * (tw + 8), 8 + r * (th + 8)))
    sheet.save(os.path.join(out_dir, rel_path))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Extract settled screens from an app screen-recording")
    p.add_argument("video")
    p.add_argument("--fps", type=int, default=12, help="analysis sampling rate (default 12)")
    p.add_argument("--still", type=float, default=3.5,
                   help="rest threshold: mean grayscale inter-frame diff 0..255 (default 3.5)")
    p.add_argument("--min-still", type=float, default=0.33,
                   help="minimum rest duration in seconds to count as a screen (default 0.33)")
    p.add_argument("--dedup", type=int, default=12,
                   help="phash16 distance to collapse ADJACENT near-identical runs (default 12)")
    p.add_argument("--global-dedup", type=int, default=6,
                   help="phash16 distance to collapse GLOBAL exact-revisits of the same screen "
                        "anywhere in the recording; tight so distinct screens survive (default 6, 0 disables)")
    p.add_argument("--min-detail", type=float, default=6.0,
                   help="reject near-blank transition frames whose grayscale stddev is below this "
                        "(default 6.0, 0 disables)")
    p.add_argument("--analyze-w", type=int, default=96, help="frame width used for motion analysis (default 96)")
    p.add_argument("--keep-brief", action="store_true",
                   help="also save sub-min-still flashes to <out>/brief/ for manual review")
    a = p.parse_args()
    if not os.path.isfile(a.video):
        sys.exit(f"No such file: {a.video}")
    extract_screens(a.video, a.fps, a.still, a.min_still, a.dedup, a.global_dedup, a.min_detail,
                    a.analyze_w, a.keep_brief)
