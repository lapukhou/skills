---
name: competitor-video-hypotheses
description: Analyse a competitor mobile-app video (onboarding, paywall, core flow, anything) and turn it into draft hypotheses in the Clever app backlog (Supabase `public.hypotheses` table, `platform='ios'`). Trigger this skill whenever the user provides a path to a video file (.mp4 / .mov / .MOV / .MP4) and asks to extract hypotheses, propose backlog ideas, analyse it for the backlog, "закинь видео в бэклог", "разложи видео на гипотезы", "video → hypotheses", or anything that obviously means "turn this competitor video into rows for the Clever app backlog". Also trigger when the user just drops a video path with terse instructions like "это конкурент, посмотри". The skill always stops for human review before writing to Supabase.
---

# competitor-video-hypotheses

End-to-end pipeline for turning a competitor app video into reviewed, screenshot-backed draft hypotheses in the Clever app backlog (Supabase `public.hypotheses`, `platform='ios'`).

## What this skill is for

The user gives a path to a competitor's screen-recording (typical: a 3–8 min iOS onboarding capture). The skill:

1. Asks Gemini 3.1 Flash Lite to **describe** the video — screens, copy, mechanics, timestamps. Gemini is **only the eyes**, not the strategist.
2. Resolves precise timestamps for every distinct mechanic worth screenshotting and extracts those frames with ffmpeg.
3. Visually verifies each frame and re-extracts at adjacent seconds if a frame caught a transition or wrong screen.
4. **You (Claude) read the description + verified screenshots and formulate the hypotheses yourself.** Gemini does not propose hypotheses — it would over-fit to the source product. As many distinct, applicable mechanics as you find — propose that many. Don't pad to a round number.
5. Presents a preview of the proposed hypotheses in chat and **waits for the user's OK / edits / drop list** before doing anything in Supabase.
6. On confirmation: inserts rows via Supabase MCP (`execute_sql` with `INSERT … RETURNING id`), then uploads screenshots into the `hyp-refs` Storage bucket and merges them into each row's `refs` JSONB via the bundled `supabase_attach.py` helper.

Hard-coded scope: project `backlog_app` at `/Users/macbook/Documents/repo/projects/backlog_app/`, Supabase table `public.hypotheses` with `platform='ios'`. Do not adapt for other projects without the user explicitly asking.

## Project rules to follow

This skill MUST follow the conventions in the project's `CLAUDE.md` (the source of truth — re-read it at the start of each run because it changes). The most load-bearing ones:

- **`title`**: English, lowercase, concise (a test handle, not a sentence). **Never name the source product.** A reader should not be able to tell from the title that this came from a competitor video. No "welmi …", "iqtrains …", "as in X", "позаимствовать у Y".
- **`description`**: Russian. **Also never name the source product.** Frame the hypothesis as if a PM proposed it from first principles. The mechanic itself goes in the description; the originating funnel goes in `source` (URL only, often empty for video sources) and screenshots go in `refs`.
- Recommended description structure: `Идея → Механика → (Контекст / Риск, если уместно) → Ожидание → Скриншот в refs`. English is allowed for proper nouns, technical terms, metric names in backticks, and direct quotes from the source UI.
- **`source`**: leave empty for video-derived hypotheses (no public URL). Only set when there's a real funnel URL.
- **`surface`**: required, must be a value from CLAUDE.md's canonical list. Do not invent values.
- **`main metric`**: required, must be one of the values in `main metric` field options. Match it to where in the funnel the change applies (e.g. holder-paywall changes → `cr paywall > trial`, not `cr start onboarding > trial`).
- **`funnel`**: usually `brain-training` for Clever onboarding-flow hypotheses. Use `adhd` / `dementia` only if the mechanic is specifically applicable to those alt-funnels.
- **`status`**: always `draft` — these are proposals, not committed work.

The skill **must not** include "Источник: [Welmi @ X:XX]" or similar attributions in the title or description. The screenshot itself is the source attribution; that's enough.

## Inputs and outputs

**Input from user**: a filesystem path to a video file. Plus optional context (one-liner about what it is — "этот конкурент Welmi-style", etc). If only the path is given, infer source name from the path (e.g. `context/competitors/welmi/welmi-20260426.MP4` → source name `welmi`, used **only** for the screenshot folder name, never for hypothesis text).

**Output**:
- Verified screenshots saved to `<project_root>/context/competitors/<source-name>/screenshots/NN_<slug>.jpg`
- A preview of N draft hypotheses in chat (one block per hypothesis with title, surface, main metric, attached screenshot path, and full Russian description)
- After user confirmation: rows inserted into `public.hypotheses` with `platform='ios'`, screenshots uploaded to the `hyp-refs` Storage bucket and merged into each row's `refs` JSONB with neutral `name` labels (no source product references).

## Workflow

You can use the bundled scripts to do the deterministic parts. Read the script docstrings before invoking.

### 1. Validate the input

- Confirm the path exists and is a video. Use `ffprobe` to get duration. If duration is < 30 s or > 15 min, flag it to the user (might not be the right kind of input).
- Resolve `<source-name>` from the path. If ambiguous, ask the user.

### 2. Re-read the project rules

Open `/Users/macbook/Documents/repo/projects/backlog_app/CLAUDE.md` and skim the canonical surface list, metric list, and the hypothesis-writing rules. CLAUDE.md is authoritative — if it has changed since this skill was written, defer to it.

### 3. Pass 1 — Gemini describes the video

Run `python scripts/analyze_video.py <video_path>`. The script:
- Uploads to Gemini Files API, waits for ACTIVE.
- Calls `gemini-3.1-flash-lite-preview` with a strict description-only prompt (no hypothesis suggestions).
- Returns a JSON dump to stdout: `{app_summary, screens: [{timestamp_seconds, screen_name, type, description, copy, interactions, psychological_lever, notable_ui_pattern}], standout_mechanics: [...]}`.

Read the result. Note which screens are actually distinctive — the standout-mechanics list and any screens with notable UI patterns are the candidates for screenshots.

### 4. Pass 2 — Resolve precise timestamps

**Do not trust pass-1 timestamps for extraction.** Pass-1 timestamps can be off by tens of seconds, sometimes by minutes — the first pass even occasionally returns timestamps past the end of the video. Use them only as ordering hints. Pass 2 is what produces extraction-ready timestamps.

For each candidate mechanic from step 3, run `python scripts/resolve_frames.py <video_path> <mechanic-name-1> <mechanic-name-2> ... --gemini-file-name <files/abc> --duration <video_seconds>`. The script reuses the already-uploaded Files API handle (printed by `analyze_video.py` as `GEMINI_FILE_NAME=files/...` on stderr) and asks Gemini for precise primary + backup timestamps for each named mechanic. Emits JSON.

If Gemini returns `null` for a mechanic, that screen does not exist in the video — drop it from the candidate list. (This happens; the first pass sometimes hallucinates plausible-sounding patterns.)

Both Gemini scripts retry transparently on `503 / UNAVAILABLE / RESOURCE_EXHAUSTED / 429 / DEADLINE_EXCEEDED` (6 attempts, exponential backoff capped at 60s). If they still fail after that, the upload is preserved — re-run with `--gemini-file-name <files/...>` to skip the re-upload.

### 5. Extract frames — and decide JPG vs GIF per mechanic

For each candidate mechanic decide first:

- **Single static screen** (paywall layout, list, chart, card) → extract one JPG with `scripts/extract_frames.py`. Default.
- **Animation or multi-screen sequence** (button shine, wheel spin, sequential checkmarks in a loader, slide-in timeline pins, trial-timeline → push-permission handshake, etc.) → make a GIF instead with `scripts/make_gif.py <video> <out.gif> --ss <start_seconds> --t <duration_seconds>`. The GIF is what gets attached to `refs`, not the source mp4 (project rule — see CLAUDE.md).

Run `python scripts/extract_frames.py <video_path> <out_dir> <ts1>:<slug1> <ts2>:<slug2> ...` for the JPG cases — script writes high-quality JPGs to `<out_dir>/<slug>.jpg`.

For GIF cases: pick a start timestamp 1–2 s before the animation begins and a duration that captures one full cycle (CTA shine: ~3 s; wheel spin: ~5 s; multi-screen sequence: enough seconds to cover both screens including the transition). Two-pass palettegen + paletteuse defaults (15 fps, 360 px wide) usually give a 3-5× size reduction vs. the mp4 with no perceptual loss.

### 6. Visually verify each frame

Read each extracted JPG with the Read tool. Look for:
- Transition mid-animation (blurry, two screens overlapping, only part of the content rendered)
- Wrong screen (Gemini's timestamp landed on the screen before/after the target)
- Status bar timer obscured / split content
- For animated step-in patterns (timeline pins sliding in, lists checkmarking sequentially): a single still can look "complete" but actually be mid-animation. **Always extract both primary and backup, read both, pick the cleaner one.** This is cheap and saves a re-extract.

If a frame is bad, try the backup timestamp from step 4, then sample ±2–3 s if needed. **Don't proceed with a bad screenshot** — a wrong frame in the preview burns user trust.

If after 2–3 attempts the frame still isn't clean, drop that hypothesis. Better to propose 4 solid hypotheses than 5 with one ugly screenshot.

**Bonus mechanics from neighboring frames:** while sampling around a transitional timestamp, you'll often catch screens that pass-1 missed — especially short-lived ones (1–2 s) like a native Apple Review Request triggered mid-onboarding, a fake-testimonial card, or a trial-day timeline. If you spot one, save it as an additional candidate; these are often the most novel mechanics in the funnel.

### 7. Formulate hypotheses (this is your job, not Gemini's)

Read Gemini's description and the verified screenshots. For each distinct mechanic that has a plausible Clever surface and a defensible metric story, draft a hypothesis. Use the description's structure:

```
Идея: <одно предложение, что меняем в Clever>

Механика: <как именно — где в воронке, какая UI-логика, какие подставляемые значения, какой триггер>

(Контекст / Риск): <если есть нюанс из CLAUDE.md — пересечение с Brain Activation Mission, прецедент в App Store ревью, существующая фича — упомянуть. Если нет — пропустить блок.>

Ожидание: рост `<metric_name>` за счёт <psychological mechanism>.

Скриншот в `refs` иллюстрирует <что именно>.
```

Surface and metric mapping cheat-sheet (refresh against CLAUDE.md if in doubt):
- Pre-quiz personalization → `onboarding-quiz` or `onboarding-welcome`, metric `cr start onboarding > trial`
- Quiz copy / framing → `onboarding-quiz`, metric `cr start onboarding > paywall` or `cr start onboarding > trial`
- Loader / "AI is analysing" → `onboarding-loader`, metric `cr start onboarding > paywall`
- Future-self / projected results storytelling → `onboarding-storytelling`, metric `cr start onboarding > paywall`
- Main paywall framing / pricing / anchor → `onboarding-paywall`, metric `cr paywall > trial` or `cr paywall > 1st purchase`
- Holder paywall (post-dismiss) → `holder-paywall`, metric `cr paywall > trial`
- Post-purchase upsells / IAP bundles → `inner-offers`, metric `cr 1st purchase > 2nd purchase`
- Whole-funnel rebrand / new alt-funnel variant → `onboarding`
- Core-tab changes (games / marathon / tests / brain) → that surface, metric usually `d1 retention freemium` or `cr trial > 1st purchase` depending on what's gated

If a mechanic doesn't map cleanly, **don't force it**. Skip it and say so in the preview.

Edge cases worth flagging in the preview rather than silently committing to:
- Mechanic with App Store review risk (wheel-of-fortune, fake countdowns, hidden cancel) — note the risk explicitly in the description's "Риск:" line.
- Mechanic that conflicts with Brain Activation Mission A/B (per CLAUDE.md, exclude that feature from "core" reasoning).
- Mechanic that's specifically web-funnel territory (Sign in with Apple for web, W2W cancel UX) — those go in `backlog_web`, not here. Drop them.

### 8. Preview to user — STOP HERE

Show the user a chat preview, one block per hypothesis:

```
**N. <title>**  ·  surface: `<surface>`  ·  metric: `<metric>`  ·  funnel: `<funnel>`
Screenshot: <path-to-jpg> — <one-line label of what's in it>

<full Russian description>
```

After listing all hypotheses, ask: "Поехали с этими, или какие-то выкинуть / переписать / переметить?" Wait for user response. **Do NOT call Supabase MCP or `supabase_attach.py` yet.**

### 9. After user confirms

Once the user says "поехали" / "ок" / "давай" / similar:

1. Confirm allowed enum values for `platform='ios'` haven't drifted:
   ```sql
   select value from public.surface_options where platform='ios' order by sort_order;
   select value from public.metric_options  where platform='ios' order by sort_order;
   ```
   Run via Supabase MCP `execute_sql`. If any value in your draft list isn't present, stop and tell the user — adding values is intentional, not something this skill should do silently.
2. Insert rows in one statement and capture the assigned UUIDs. `product_id` resolves inline — there's one product today (`clever`):
   ```sql
   insert into public.hypotheses (product_id, platform, title, description, status, funnel, surface, main_metric)
   values
     ((select id from public.products where slug='clever'), 'ios', '<title 1>', $$<russian description 1>$$, 'draft', 'brain-training', '<surface>', '<metric>'),
     ((select id from public.products where slug='clever'), 'ios', '<title 2>', $$<russian description 2>$$, 'draft', 'brain-training', '<surface>', '<metric>')
   returning id, title;
   ```
   Use `$$...$$` dollar-quoting so descriptions can contain quotes and backticks. The `source` column stays empty for video-derived rows (no public URL).
3. Upload + attach screenshots: `python scripts/supabase_attach.py <project_root> <uuid>:<screenshot_path>:<visible_name> ...`. The script uploads each file to `hyp-refs` Storage at `app/<uuid>/<filename>` and merges entries into the row's `refs` JSONB. It reads `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` from `<project_root>/.env` and `<project_root>/.env.local`.
4. **Visible-name labels must also be neutral.** Don't write `<source-product> onb @0:22 - Choose your coach` — write `coach selection card with Most Popular badge`. Describe what's in the screenshot, not where it came from. This rule applies to ANY source product, not just the example.
5. Verify: `select id, title, jsonb_array_length(refs) as n from public.hypotheses where id in ('<uuid>', ...);` and confirm `n` matches what you sent. Report the final list of UUIDs to the user.

## Why each piece of the workflow exists

- **Gemini-only-describes (not hypothesizes)**: a model that just watched a Welmi onboarding will helpfully suggest "do exactly what Welmi does". You (Claude) have the project's CLAUDE.md, the existing backlog, the App-Store-review history, and the metric semantics. You make better hypotheses.
- **Two-pass timestamp resolution**: first-pass timestamps are heuristic guesses from a coarse description. Asking Gemini specifically "where in the video is mechanic X" with the option to give a backup timestamp produces much cleaner frames.
- **Visual verification before propose**: a transition-mid-animation frame in the preview makes the user lose trust. Re-extracting is cheap.
- **Review-first**: hypothesis copy is judgement-heavy. The user knows things you don't — recent A/B results, on-hold experiments, what's been tried before. Always let them edit before commit.
- **Hard-coded project**: the rules in CLAUDE.md (surfaces, metrics, language conventions, "don't reference source product") are specific to `backlog_app`. Generalising prematurely would weaken every step.

## Bundled scripts

See `scripts/`:
- `analyze_video.py` — Gemini Pass 1 (description only, no hypotheses).
- `resolve_frames.py` — Gemini Pass 2 (precise timestamps for named mechanics).
- `extract_frames.py` — ffmpeg helper for static screens (one JPG per timestamp).
- `make_gif.py` — ffmpeg helper for animations / sequences (one GIF, two-pass palette).
- `supabase_attach.py` — Supabase Storage upload + `refs` JSONB merge (replaces the old Baserow REST flow).

`supabase_attach.py` reads `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` from `<project_root>/.env` / `.env.local`; the Gemini scripts read `GEMINI_API_KEY` from `.env`. They print JSON or short status lines so you can pipe / parse them.

## What this skill does NOT do

- Does not write to `backlog_web`. Web-funnel hypotheses (W2W cancel UX, web paywalls, Sign in with Apple for web) belong in the separate web project. If the video is a web funnel, tell the user and stop.
- Does not auto-confirm. Always pause for review before writing to Supabase.
- Does not generate hypotheses inside the Gemini call. Gemini describes; you formulate.
- Does not invent surfaces or metrics not in the canonical CLAUDE.md lists.
