---
name: video-screen-extractor
description: >-
  Extract the distinct, fully-rendered screens from an app screen-recording
  video (.mp4/.mov/.webm) — one clean still per UI state, with the transition
  frames, loaders, and half-faded buttons removed, and nothing important
  missed. Use this skill WHENEVER the user has a video of an app/website and
  wants the screens, frames, screenshots, or stills out of it — e.g. "pull the
  screens out of this screen recording", "grab a screenshot of every screen in
  this demo", "I have a .mov of the onboarding, get me the frames", "turn this
  app walkthrough into images", "extract the UI states from this capture",
  "вытащи экраны из записи", "нарежь видео на кадры экранов". Reach for it even
  when the user just says "frames"/"screenshots from a video" without naming the
  method — naive ffmpeg-fps dumping gives blurry transition frames and misses
  screens, which this skill exists to fix. This skill ONLY produces the curated
  frames; it does NOT build mockups, HTML, design boards, or documents from them
  (that is a separate downstream step).
---

# Video screen extractor

Turn an app **screen-recording** into a clean set of **one still per distinct screen** — settled (buttons fully drawn, loaders finished), complete (no screen silently dropped), and labeled with timestamps for easy curation.

This skill stops at the curated frames. Embedding them into mockups, an HTML board, a PDF, or docs is **out of scope** — hand the frames off and let the downstream task take over.

## Why not just `ffmpeg -vf fps=2`?

Two failure modes ruin naive extraction, and they're the whole reason this skill exists:

- **Animation artifacts.** Dumping at a fixed rate (or keeping the first frame of each change) lands you *mid-animation* — a half-slid screen transition, a spinner, a CTA still fading in from a "read-gate". These look broken and are useless as a reference.
- **Missed screens.** Perceptual-hash dedup on a coarse hash collapses screens that share a layout (dark background + centered hero image + bottom button all hash alike), keeping only one and dropping the rest. A whole screen vanishes without warning.

The fix is to look for **moments of rest** instead of sampling blindly. A real screen is a stretch of time where the picture stops moving; a transition/loader/fade is motion. Pick the most stationary frame of each rest stretch and you get the settled state every time. See `references/algorithm-and-tuning.md` for the full method.

## Workflow

### 1. Run the extractor

```bash
python3 scripts/extract_screens.py /path/to/recording.mp4
```

It writes a `<videoname>_screens/` folder next to wherever you run it:
- `screen_NN__tSS.S__durX.Xs.png` — one full-res still per screen; the filename carries its **timestamp** and how **long** that screen was on-screen.
- `manifest.csv` — `n, file, t_sec, dur_sec, phash` for every screen.
- `contactsheet.png` — all screens tiled with `#NN t=.. dur=..` labels, for a fast overview.

Dependencies: `ffmpeg` + `ffprobe` on PATH, and `pip install Pillow imagehash`. If imports fail, install with `pip3 install --break-system-packages Pillow imagehash`.

### 2. Look at the contact sheet

Read `<videoname>_screens/contactsheet.png`. Scan for two things:
- **Artifacts** — any frame that's clearly mid-transition (two screens overlapping, a visible slide, a spinner). With default settings these should be gone: high-motion frames never form a stable run, and near-blank frames (a sheet mid-present, a dark-over-dark fade) are rejected by the `--min-detail` guard and reported. If a transition still slips through, the rest threshold is too loose (see tuning).
- **Completeness** — does every screen you'd expect appear once? The `dur_sec` label helps you judge importance: a 3-second screen is load-bearing; a 0.3-second one may be a sub-state or a flash. The same screen revisited later (back to home, reopened tab) is collapsed to one frame by the global-dedup pass, so a recurring screen shows up once, not N times.

### 3. Coverage check — the step that stops you missing screens

Don't trust the count blindly. Confirm nothing was dropped:
- Skim the manifest's `t_sec` column for **gaps** — a long jump between timestamps can mean a screen got merged away.
- If the console printed a **"brief flashes were dropped"** note, a screen may have been shown for less than `min-still`. Re-run with `--keep-brief` to dump those into `<out>/brief/` and eyeball them.
- When in doubt, scrub the original video at the suspicious timestamp to see what was actually there, then adjust parameters and re-run.

This is the habit that prevents the classic "you missed a screen" failure: **over-keeping is safe** (you curate dupes away later), under-keeping silently loses information.

### 4. Tune only if needed

Defaults (12 fps, still 3.5, min-still 0.33s, dedup 12, global-dedup 6, min-detail 6) are tuned for typical phone onboarding/walkthrough captures. If the result is off, change **one knob at a time** — the symptom→knob table is in `references/algorithm-and-tuning.md`. Quick intuition:
- Transition frames slipping through → **lower `--still`**.
- A near-blank/dimmed transition frame slipped through → **raise `--min-detail`**; a real but very sparse screen got rejected → **lower `--min-detail`** (0 disables).
- Same screen appearing 2–3× back-to-back (e.g. an animated hero splits it) → **raise `--dedup`**.
- The same screen recurring at different points in the recording → **raise `--global-dedup`**; two distinct screens that share a template got merged → **lower `--global-dedup`** (0 disables).
- Distinct screens collapsing into one → **lower `--dedup`**.
- A briefly-shown screen missing → **lower `--min-still`** or use `--keep-brief`.

### 5. Hand off the curated frames — and account for every one

Once the set looks clean and complete, you're done extracting. Report what you produced — the folder, the screen count, anything you tuned.

**If a downstream step selects a subset** of these frames (a board, a doc, a deck only needs some of them), this is where screens get silently lost a SECOND way — not in extraction, but in curation. Watch for it:

- **Distinct screens often look alike.** "BUILD AUTOMATION ONE" and "BUILD AUTOMATION TWO" share a checklist layout; a privacy explainer and a permission prompt share a dark hero. Judge distinctness by **headline / step / purpose**, not by visual gestalt. The extractor already collapsed true duplicates — anything it kept is probably a different screen.
- **Default to KEEP.** Only drop a frame when it's the *identical screen in the identical state* (a mascot-pose or step-progression recapture). When unsure, open it and read it before dropping.
- **Prove it mechanically.** After the subset is chosen, run the coverage gate so every manifest row is consciously kept or dropped — never silently:

  ```bash
  # if the artifact references screen filenames:
  python3 scripts/coverage_check.py <name>_screens/manifest.csv --artifact mockups.html
  # if it embeds images (e.g. base64), pass the numbers you used:
  python3 scripts/coverage_check.py <name>_screens/manifest.csv --used 1,4,5,7,12,22,29,...
  ```

  It lists every screen NOT in the artifact. Look at each: keep it, or note *why* it's a true duplicate. Report the dropped ones with reasons so the user sees it was a choice, not an accident.

If the user wants something built *from* these frames (a mockup board, a doc, a prototype), that build is a separate task — but the coverage gate above is how you guarantee it doesn't quietly omit a screen.

## Notes

- The output stills include whatever the recording itself shows — its real status bar, a screen-recording indicator dot, system permission dialogs. That's faithful capture, not noise; don't try to clean it here.
- Works for any app/website capture, light or dark, phone or desktop aspect ratio — the motion analysis is resolution-agnostic.
- The full-res grab uses fast `-ss` seek to the settled timestamp; because the target is inside a rest stretch, being off by a frame still lands on the settled state.

For the algorithm internals, parameter reference, and edge cases (animated backgrounds, looping video previews, very brief screens), read `references/algorithm-and-tuning.md`.
