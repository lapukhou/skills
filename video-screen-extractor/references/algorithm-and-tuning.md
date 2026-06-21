# Algorithm & tuning

Read this when the defaults don't give a clean, complete set, or when you need to understand *why* the method works so you can adapt it to an unusual capture.

## The method, step by step

The script (`scripts/extract_screens.py`) turns "find the screens" into "find the moments of rest":

1. **Dense low-res sample.** Extract frames at `--fps` (default 12) scaled to `--analyze-w` px wide (default 96). Low res is deliberate: it makes the motion signal about *layout*, not pixels, and keeps analysis cheap. Full-res frames are grabbed later only for the chosen timestamps.
2. **Inter-frame motion.** For each frame, motion = mean absolute grayscale difference vs. the previous frame (0..255). A screen transition moves the whole layout → large value. A settled screen with a subtly animating element (a breathing hero, a blinking cursor) → small value. A spinner/loader keeps changing → stays high until it resolves.
3. **Stable runs.** Walk the motion series; a *stable run* is a contiguous stretch where motion stays below `--still` for at least `--min-still` seconds. Transitions, loaders, and button fade-ins are high-motion, so they never form a stable run — they're excluded by construction, not by a blacklist.
4. **Settled representative.** Within each run, pick the frame with the lowest local motion (most stationary instant). For a screen whose button fades in, the fade is motion *before* the run starts, so any frame in the run already shows the finished button. This is the key difference from "keep the first frame of a cluster," which lands mid-fade.
5. **Blank-transition rejection.** A few transitions *do* settle the motion signal: a sheet sliding up holds a near-uniform dark card over a dimmed background for a beat, and a dark-over-dark cross-fade is momentarily still. These aren't real screens. A real screen carries visual detail, so reject any representative whose grayscale standard deviation is below `--min-detail`. (In practice blank transitions measure stddev ≈ 2–3 while the sparsest real screen is ≈ 16+, so the guard has wide margin.) Rejections are reported, never silent.
6. **Two-stage dedup.** Sort representatives by time, then:
   - **Adjacent** (threshold `--dedup`, generous): collapse a representative into the *immediately previous* one if their phash (hash_size=16, 256-bit) distance ≤ `--dedup`. This fixes "one screen split into two runs by a mid-screen animation." The longer (more settled) instance wins. Because it only merges temporally adjacent runs, two *different* screens sharing a template are never merged here.
   - **Global** (threshold `--global-dedup`, tight): then drop any remaining representative that matches an *earlier kept* one anywhere in the recording within the tight distance — the same screen revisited (back to home, reopened a tab). The first occurrence (earliest in the flow) is kept. The threshold is deliberately small so only near-identical frames merge; distinct screens that share a template differ by more and survive. Set to 0 to keep every revisit (e.g. when you're documenting a flow where returning to a screen matters).
7. **Full-res grab + manifest + contact sheet.** Seek to each timestamp, save the still, write `manifest.csv`, tile a labeled `contactsheet.png`.

Why phash **hash_size=16** and not the default 8: an 8×8 hash captures only the coarse blob structure, so "dark bg + centered image + bottom button" screens look identical and collapse. 16×16 captures enough of the text/structure to tell them apart. Pair it with **adjacent-only** merging and distinct sequential screens are safe even at a generous threshold.

## Parameters

| Flag | Default | What it controls |
|------|---------|------------------|
| `--fps` | 12 | Analysis sampling rate. Higher = finer timing and catches briefer screens, but slower. |
| `--still` | 3.5 | Rest threshold (mean grayscale diff, 0..255). Below it = "not moving". |
| `--min-still` | 0.33 | Minimum rest duration (seconds) to count as a real screen. Filters flashes. |
| `--dedup` | 12 | phash16 distance to merge **adjacent** near-identical runs (animation-split). |
| `--global-dedup` | 6 | phash16 distance to merge **global** exact-revisits of the same screen anywhere in the recording. Tight, so distinct screens survive. 0 disables. |
| `--min-detail` | 6.0 | Reject near-blank transition frames whose grayscale stddev is below this. 0 disables. |
| `--analyze-w` | 96 | Width of the analysis frames. Affects motion sensitivity, not output resolution. |
| `--keep-brief` | off | Also dump sub-`min-still` flashes to `<out>/brief/` for manual review. |

## Symptom → knob

Change **one knob at a time** and re-run; the run is cheap.

| Symptom | Fix |
|---------|-----|
| Transition / overlapping-screen / spinner frames slip into the output | **Lower `--still`** (e.g. 2.5–3.0). Stricter rest = transitions excluded. |
| A blank / dimmed / mostly-empty transition frame slipped through (e.g. a sheet mid-present) | **Raise `--min-detail`** (e.g. 8–10) so near-uniform frames are rejected. |
| A real but very sparse screen (near-black splash with a small logo) got rejected | **Lower `--min-detail`** (e.g. 3) or set it to 0 to disable the blank guard. |
| A button/loader still looks mid-animation in some stills | **Lower `--still`**, and/or **raise `--min-still`** so only longer-settled stretches qualify. |
| The same screen appears 2–3× **back-to-back** (an animated hero or autoplaying preview splits it) | **Raise `--dedup`** (e.g. 16–20) so the adjacent near-dupes merge. |
| The same screen recurs at **different points** (user navigated back to home / reopened a tab) | **Raise `--global-dedup`** (e.g. 8–10) so the revisits collapse to one. |
| Two genuinely different screens collapsed into one | **Lower `--dedup`** (e.g. 6–8); if they merged across distant timestamps, **lower `--global-dedup`** (e.g. 3–4) or set it 0. |
| A screen you know exists is missing entirely | It was likely too brief or too animated. **Lower `--min-still`** (e.g. 0.2) and/or **raise `--fps`** (e.g. 15–20); run with **`--keep-brief`** to see flashes. Then scrub the video at that timestamp to confirm. |
| Way too many near-duplicate stills | **Raise `--still` slightly** and/or **raise `--min-still`** so only clearly-distinct rests survive; or **raise `--dedup`** / **`--global-dedup`**. |

## Edge cases

- **Looping video previews / animated backgrounds.** A screen that's *entirely* moving (an autoplaying video feed, a full-screen animation) may never fall below `--still` and so produces no stable run. Mitigations: raise `--still` so the quasi-steady parts qualify, raise `--analyze-w` modestly so structure dominates over the moving region, or accept that such a screen needs a manual grab. If a whole screen is missing and it had heavy motion, this is why.
- **Very brief screens (< `min-still`).** Intentional flashes (a toast, a 0.2s confirmation) won't form a stable run. Use `--keep-brief` to capture them for review, then decide if they belong in the set.
- **Slow cross-fades between screens.** A long dissolve has sustained mid-motion; the *destination* screen still settles afterward and is captured. The dissolve itself correctly produces no representative.
- **Scrolling content.** Scrolling is motion, so a mid-scroll position won't be captured; the resting position (top or where the user stopped) will. If you specifically want a scrolled state, grab it manually at that timestamp.

## Coverage QA (do this before declaring done)

The method over-keeps rather than under-keeps, but verify completeness anyway:
1. Open `contactsheet.png` and confirm every expected screen appears, settled.
2. Scan `manifest.csv` `t_sec` for large gaps that could hide a merged-away screen.
3. If the console reported dropped brief flashes, re-run with `--keep-brief` and inspect `<out>/brief/`.
4. Scrub the source video at any suspicious timestamp to ground-truth what was shown.

Under-keeping silently loses information; over-keeping is cheap to curate. When unsure, keep more and prune during curation.
