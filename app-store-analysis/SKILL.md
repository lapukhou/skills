---
name: app-store-analysis
description: This skill should be used when the user asks to "analyze an app", "analyze an App Store app", "generate app report", "app intelligence report", "fetch app data from FoxData", "analyze app ratings", "analyze app reviews", "compare app performance across countries", or provides a single App Store ID and country codes for analysis. Analyzes ONE app per run (multiple regions allowed) — produces a single Markdown report with FoxData metadata, screenshot analysis, and review sentiment over the last 6 months.
version: 0.9.3
---

# App Intelligence Expert

Analyze **one** iOS application at a time using the FoxData API and generate a comprehensive Markdown report. Accept a single App Store ID plus a list of 2-letter country/region codes, fetch data for every region, and produce a single per-app report.

> **Single-app skill.** Each run analyzes exactly one App Store ID. If the user supplies multiple IDs, ask which one to analyze or run the skill separately per ID. The `--id` flag on both scripts is singular and rejects comma-separated values.

> **Why FoxData, not SensorTower?** SensorTower's public `app.sensortower.com/api/ios/apps` endpoint is now behind bot protection and returns blocks. FoxData's `platform.foxdata.com/apiv1/ap-api/dashboard/as/appInfo` endpoint is the current data source. FoxData returns less data — no rating counts, per-star breakdown, featured reviews, monthly revenue/downloads, category rankings, related apps, or full version history. Report sections that depended on those fields are omitted.

## Workflow

### Step 1: Collect Input

Obtain from the user:
- **App Store ID** — a single numeric ID (e.g., `544007664` for YouTube). Not a list.
- **Country / region codes** — one or more 2-letter ISO codes (e.g., `us`, or `us,gb,de`). The scripts uppercase them automatically for FoxData. **If the user does not specify any region, default to `us`** — don't prompt for confirmation, just proceed with US-only analysis.

If the user provides an app name instead of an ID, ask for the numeric App Store ID. If the user provides multiple IDs, ask which one to analyze first.

### Output Layout (applies to every step below)

**Everything this skill produces goes into a single folder named `{app_id}-{slug}`**, created in the current working directory. The slug is derived from `data.name` in the FoxData `appInfo` response: ASCII-transliterated, lowercased, non-alphanumeric runs collapsed to `-`, trimmed, and truncated to 50 chars (fallback: `app`). Example: App Store ID `6758021281` with name `"Wayk: Alarm Clock to Wake Up"` → folder `6758021281-wayk-alarm-clock-to-wake-up/`.

Do not scatter files into separate top-level folders like `foxdata_data/` or `foxdata_reviews/`, and do not drop reports at the working root.

**Region folders sit at the app-folder root.** Each region is self-contained: its `appinfo.json`, `reviews.json`, screenshots, and icon all live inside `{app_id}-{slug}/{region}/`.

**During the run** (everything present):

```
<working_dir>/
└── {app_id}-{slug}/
    ├── us/
    │   ├── appinfo.json                 ← Step 2 — INTERMEDIATE
    │   ├── reviews.json                 ← Step 3b — INTERMEDIATE
    │   ├── screenshots/
    │   │   └── ss_YYYYMMDD/             ← Step 4 (date folder, many files)
    │   │       ├── 01.png
    │   │       └── ...
    │   └── icon/
    │       └── ic_YYYYMMDD.png          ← Step 4b (date in filename)
    ├── gb/
    │   ├── appinfo.json
    │   ├── reviews.json
    │   ├── screenshots/ss_YYYYMMDD/01.png, 02.png, ...
    │   └── icon/ic_YYYYMMDD.png
    └── rpt_YYYYMMDD_us_gb.md             ← Step 5 report (at app-folder root)
```

**After Step 5b cleanup** (final deliverable — `appinfo.json` and `reviews.json` removed):

```
<working_dir>/
└── {app_id}-{slug}/
    ├── us/
    │   ├── screenshots/ss_YYYYMMDD/01.png, 02.png, ...
    │   └── icon/ic_YYYYMMDD.png
    ├── gb/
    │   ├── screenshots/ss_YYYYMMDD/01.png, 02.png, ...
    │   └── icon/ic_YYYYMMDD.png
    └── rpt_YYYYMMDD_us_gb.md
```

`appinfo.json` and `reviews.json` are **intermediate** — they exist only so Claude can read structured data while drafting the report. Images and the `.md` report are the permanent artifacts.

The scripts create the `{app_id}-{slug}/` folder automatically (they `mkdir -p` as needed). Always pass `--output .` (or omit — that's the default) so the scripts honor the layout above. Both scripts print the resolved folder path on a final line prefixed with `FOLDER=` — capture that when you need the exact path for subsequent steps.

**Re-running on an already-analyzed app:** if a folder matching `{app_id}-*` already exists in the working directory (from a previous run), **all four scripts reuse it and drop new data inside** — they do NOT create a second folder, even if the store-side app name has drifted since the last run. New image snapshots land as siblings of the old ones thanks to the date stamps (`ss_YYYYMMDD`, `ic_YYYYMMDD`); each new run's report also carries today's date in its filename (`rpt_YYYYMMDD_<regions>.md`), so multiple reports accumulate over time.

Folder resolution rules when running the scripts manually:
- All four scripts — first look for an existing `{output}/{app_id}-*` folder; if exactly one exists, they reuse it.
- If none exists — `fetch_app_data.sh` derives the slug from the **first region's** response and creates the folder; the three Python scripts probe `appInfo` for the first region to derive the slug and create the folder.
- If **multiple** `{app_id}-*` folders exist, all scripts abort — resolve manually by deleting stale folders.

### Step 2: Fetch Data

Use the bundled fetch script. It writes into `./{app_id}-{slug}/{region}/appinfo.json`:

```bash
bash scripts/fetch_app_data.sh --id APP_ID --countries "us,gb,de"
```

The `--id` flag is singular and rejects comma-separated values.

**Alternative (manual via curl):**

```
https://platform.foxdata.com/apiv1/ap-api/dashboard/as/appInfo/{app_id}?id={app_id}&region={REGION}&imageWidth=1200
```

- `region` must be uppercase (`US`, `GB`, `DE`).
- The response wrapper is `{ "code": 200, "msg": "Success", "data": { ... } }` — all fields live under `data`.

### Step 3: Read and Parse Data

Read each region's `appinfo.json` from `{app_id}-{slug}/{region}/appinfo.json`. For API response field reference, consult `references/api-response-schema.md`.

Key data points to extract per region (all under `data`):
- **Identity**: `name`, `subTitle`, `developer`, `sellerName`, `packageName`, `storeUrl`, `category`, `sumCategory`
- **Ratings**: `avgRating`, `storeRating`, `visibilityScore` *(no rating count, no per-star breakdown, no featured reviews)*
- **Monetization**: `appPrice`, `priceFormatted`, `free`, `inAppPurchases[]` (each has `name` + `price`), `inAppPurchasesSize` *(no revenue/download estimates)*
- **Technical**: `version`, `versionNotes`, `size` (bytes), `requirementsString`, `appleWatchSupported`
- **Categorization**: `category`, `categoryIdList`, `sumCategory`, `tags[]` (topical tags)
- **Availability**: `lastUpdateTime` (ms), `releaseDate`, `status`, `region`
- **Description**: `describe` (plain text with `\n`), `subTitle`, `promotionalText`
- **Media**: `screenshot.iphone` (primary); fall back to `screenshot.ipad`, `screenshot.iphone65`, or `screenshot.iphoneD74`

Sections unavailable from FoxData (omit or mark `N/A`):
- Category rankings (Top Free / Top Grossing, per device)
- Related / competing apps
- Worldwide monthly downloads and revenue
- Full version history
- Historical rating count / per-star breakdown from `appInfo` (fill this gap via the reviews endpoint — see Step 3b)

### Step 3b: Fetch Reviews (Last 6 Months)

Use the bundled Python script. It writes into `./{app_id}-{slug}/{region}/reviews.json`:

```bash
python3 scripts/fetch_reviews.py --id APP_ID --countries "us,gb,de" --months 6
```

The `--id` flag is singular and rejects comma-separated values.

Each file is wrapped in:
```json
{
  "appId": "...", "region": "US",
  "months_back": 6, "cutoff_unix_seconds": ...,
  "total_in_window": 242, "count_collected": 242, "fetched_all": true,
  "reviews": [ { commentId, observerName, rating, title, content,
                 commentTime, ts, asVersion, reply, ... }, ... ]
}
```

**Important notes on the reviews endpoint:**
- `POST https://platform.foxdata.com/apiv1/ap-api/comments/v2/page`
- Requires a browser-like `User-Agent` header — Python's default `python-urllib/*` is rejected with HTTP 403. The bundled script already sends a Chrome UA.
- `startTime` is in **unix seconds** (not milliseconds). `commentTime` in each review is also seconds.
- `pageSize: 1000` + pagination via `currPage` / `totalPage` covers all reviews in the window in one or two requests for typical apps.
- `lang` is metadata language only — review content stays in whatever the reviewer wrote.

**Alternative (manual POST via curl):**
```bash
curl -X POST 'https://platform.foxdata.com/apiv1/ap-api/comments/v2/page' \
  -H 'Content-Type: application/json' \
  -d '{"appId":"APP_ID","region":"US","store":"AS","lastTs":null,"pageSize":1000,"keywords":"","starList":[1,2,3,4,5],"reply":null,"deleted":null,"startTime":UNIX_SECONDS_CUTOFF,"endTime":null,"type":"NEWEST","currPage":1,"lang":"en-GB"}'
```

### Step 4: Download and Analyze Screenshots

Before generating the report, download and visually analyze the App Store screenshots. This step is **mandatory** — the report must not be generated until screenshot analysis is complete. Screenshots are **always saved to disk** (not just analyzed inline) so they're archived alongside the rest of the per-app artifacts.

1. **Download screenshots** with the bundled script. It saves 1200px PNGs into a date-stamped per-region folder (`ss_YYYYMMDD` where `ss` means "screenshots"), so historical snapshots are preserved across runs:

   ```bash
   python3 scripts/fetch_screenshots.py --id APP_ID --countries "us,gb,de"
   ```

   Output layout — screenshots live inside each region folder:
   ```
   {app_id}-{slug}/
   ├── us/screenshots/ss_YYYYMMDD/01.png, 02.png, ...
   ├── gb/screenshots/ss_YYYYMMDD/01.png, 02.png, ...
   └── de/screenshots/ss_YYYYMMDD/01.png, 02.png, ...
   ```

   The script reads URLs from `data.screenshot.iphone` in the region's appinfo JSON (fallback order: `iphone` → `ipad` → `iphone65` → `iphoneD74`). All URLs are normalized to `/1200x0w.png` via Apple's image service, so fallback sources are also resized to 1200px width. Screenshots are numbered `01.png`, `02.png`, ... in the developer-chosen order (first screenshot = most important per Apple's guidance). If the region's appinfo JSON is missing locally, the script fetches it on demand and writes it to `{app_id}-{slug}/{region}/appinfo.json`.

2. **Visually analyze every screenshot** to identify:
   - **App Positioning** — How the app presents itself to users: its core value proposition, target audience, visual branding style, tone (professional, playful, premium, etc.), and the key message communicated through the screenshot sequence as a whole.
   - **Highlighted Features** — Specific features, capabilities, and use cases showcased in each screenshot. Note the order of presentation (what comes first is prioritized by the developer), UI patterns, and any unique selling points emphasized.

3. **Compile findings** into two dedicated report sections (see report template): `Positioning (from Screenshots)` and `Key Features (from Screenshots)`. Base the written analysis on the US screenshots by default; call out notable localization differences (copy, feature order, visuals) if other regions were downloaded and diverge meaningfully.

If screenshots are unavailable for a region across all device keys, the script prints `No screenshots available` and skips that region. If US screenshots are missing entirely, note this in the report and skip the screenshot-based sections.

### Step 4b: Download the Icon

Always save the app icon alongside the screenshots, using the same date-stamped per-region pattern. The icon is a visual signature of the app's branding and is useful for side-by-side competitive comparison or tracking how branding evolves over time.

```bash
python3 scripts/fetch_icon.py --id APP_ID --countries "us,gb,de"
```

Output layout — the icon lives inside each region's `icon/` subfolder, with the date baked into the filename (no nested date folder, unlike screenshots):

```
{app_id}-{slug}/
├── us/icon/ic_YYYYMMDD.png
├── gb/icon/ic_YYYYMMDD.png
└── de/icon/ic_YYYYMMDD.png
```

Re-running on a different day creates a sibling file (`ic_20260420.png`, `ic_20260505.png`, …) inside the same `icon/` folder, preserving history without another directory level.

The script reads `data.icon` from the region's appinfo JSON (fetches it on demand if missing), normalizes the CDN URL to `/1200x1200w.png` via Apple's image service so the saved file is always full-resolution regardless of what FoxData returned, and writes `ic_YYYYMMDD.png` into `{region}/icon/`. For most apps the icon is identical across regions — per-region folders still keep the layout uniform and capture the rare case where localization differs.

### Step 5: Generate the Report

Generate a Markdown report file following the template in `references/report-templates.md`.

Filename convention: `rpt_YYYYMMDD_<region1>_<region2>_....md`, placed **inside the app's folder** at `{app_id}-{slug}/rpt_YYYYMMDD_<regions>.md`.

- `YYYYMMDD` — today's date in UTC, matching the `ss_YYYYMMDD` / `ic_YYYYMMDD` stamps used by the screenshot and icon scripts. Using the same date stamp makes it obvious which image snapshots the report was built from.
- `<region1>_<region2>_...` — every 2-letter region code the analysis covered, lowercase, separated by `_`, **in the order the user specified them** (do not sort alphabetically).

Examples:
- US-only analysis: `rpt_20260420_us.md`
- US + Brazil + UK (in that order): `rpt_20260420_us_br_gb.md`

Never save the report to the working root — the per-app folder is the single source of truth for everything about the app.

The report consolidates data from all queried regions into a single document with:
- App overview and metadata
- Ratings (store rating + avg rating + visibility score)
- **User reviews (last 6 months)** — per-region rating distribution, per-version breakdown, praise/complaint themes with quotes, feature requests, notable reviews, takeaways
- Monetization analysis (pricing, IAP catalog, inferred revenue model)
- Per-region comparison (price, rating, status, last update)
- Tags & topical categorization
- Current version info
- Full app description

For the reviews section, process every review in `data.reviews` from each `{region}/reviews.json` file:
- Compute rating distribution (count and % per star) for each region.
- Group reviews by `asVersion` to spot version-specific issues.
- Read review `title` + `content` to extract recurring themes. Use **exact quotes** when citing — do not paraphrase.
- Separate themes into praise (4–5★), complaints (1–2★), and explicit feature requests (any rating).
- If `count_collected == 0`, replace the section with a single line noting no reviews in the window.

### Step 5b: Clean Up Intermediate JSON

Once the report is written and verified, **delete the intermediate JSON files** from every region folder. `appinfo.json` and `reviews.json` exist only so Claude can read structured data while drafting the report — they're not part of the final deliverable. Images and the report are.

```bash
rm -f {app_id}-{slug}/*/appinfo.json {app_id}-{slug}/*/reviews.json
```

Skip this step if the report failed to generate or is obviously incomplete — the JSON is the only way to recover without re-hitting FoxData. Do this step **only after** the `.md` report is fully written.

### Step 6: Present Results

Inform the user where the report file has been saved (`{app_id}-{slug}/rpt_YYYYMMDD_<regions>.md`). Provide a brief verbal summary highlighting:
- Regions covered and total reviews in window
- Standout findings (overall rating, visibility score, IAP catalog shape)
- Top complaint theme and top praise theme from reviews
- Notable cross-region differences (pricing, IAPs, copy)
- Any failed data fetches

## Data Formatting Rules

- Timestamps (milliseconds) → `YYYY-MM-DD` format
- Large numbers → comma-separated (e.g., `1,234,567`)
- File size (`size`, bytes) → divide by 1,048,576, show as MB (1 decimal)
- Percentages → 1 decimal place
- Missing/null values → `N/A`
- `describe` → preserve `\n` line breaks; no HTML stripping needed (FoxData returns plain text)
- IAP prices → keep FoxData's formatted string (e.g., `"$9.99"`)

## Additional Resources

### Reference Files

- **`references/api-response-schema.md`** — Complete FoxData API response field documentation with types, descriptions, and data interpretation notes (covers both `appInfo` GET and `comments/v2/page` POST endpoints).
- **`references/report-templates.md`** — Detailed Markdown template for the single-app report, including formatting guidelines.

### Scripts

All scripts share the same per-region layout: region folders live at the root of `{app_id}-{slug}/`, and each script writes its artifact into `{region}/...`.

- **`scripts/fetch_app_data.sh`** — Bash script to fetch FoxData `appInfo` for one app across one or more regions. Flags: `--id` (single, required), `--countries` (comma-separated, **default `us`**), `--output` (default `.`). Writes to `{output}/{app_id}-{slug}/{region}/appinfo.json`. **Reuses an existing `{app_id}-*` folder if one is already in place**; otherwise derives the slug from `data.name` on the first successful fetch and creates the folder. Normalizes region codes to uppercase, rate-limits requests, and checks both HTTP status and the envelope `code` field. Rejects comma-separated `--id`. Aborts if multiple `{app_id}-*` folders exist. Prints `FOLDER=...` at the end.
- **`scripts/fetch_reviews.py`** — Python 3 script to fetch FoxData reviews (POST `comments/v2/page`) for one app across one or more regions within a date window. Flags: `--id` (single, required), `--countries` (**default `us`**), `--months` (default 6), `--output` (default `.`), `--lang`, `--page-size`, `--max-pages`. Writes to `{output}/{app_id}-{slug}/{region}/reviews.json`. Resolves the folder by globbing `{app_id}-*`; if absent, probes `appInfo` to derive the slug. Paginates through `totalPage`, sends a Chrome `User-Agent` (required to bypass FoxData's 403 on `python-urllib`), and writes combined JSON per region including `count_collected`, `total_in_window`, and `fetched_all`. Rejects comma-separated `--id`. Prints `FOLDER=...` at the end.
- **`scripts/fetch_screenshots.py`** — Python 3 script to download 1200px App Store screenshots into a date-stamped folder inside each region. Flags: `--id` (single, required), `--countries` (**default `us`**), `--output` (default `.`). Writes to `{output}/{app_id}-{slug}/{region}/screenshots/ss_YYYYMMDD/NN.png`. Reads URLs from `data.screenshot.iphone` (fallback: `ipad`, `iphone65`, `iphoneD74`), normalizes every URL to `/1200x0w.png` via Apple's image service, and numbers files `01.png`, `02.png`, ... in developer-chosen order. If a region's appinfo JSON is missing, it's fetched on demand. Rejects comma-separated `--id`. Prints `FOLDER=...` at the end.
- **`scripts/fetch_icon.py`** — Python 3 script to download the 1200×1200 App Store icon into each region's `icon/` folder, with the date in the filename. Flags: `--id` (single, required), `--countries` (**default `us`**), `--output` (default `.`). Writes to `{output}/{app_id}-{slug}/{region}/icon/ic_YYYYMMDD.png`. Reads `data.icon` from the region's appinfo JSON (fetches on demand if missing) and normalizes the URL to `/1200x1200w.png` via Apple's image service. Rejects comma-separated `--id`. Prints `FOLDER=...` at the end.
