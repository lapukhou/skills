---
name: app-intelligence-expert
description: This skill should be used when the user asks to "analyze apps", "analyze App Store apps", "generate app report", "compare mobile apps", "app intelligence report", "fetch app data from SensorTower", "analyze app ratings", "compare app performance across countries", or provides App Store IDs and country codes for analysis. Provides a complete workflow for fetching SensorTower iOS app data and generating detailed Markdown analysis reports.
version: 0.1.0
---

# App Intelligence Expert

Analyze iOS mobile applications using the SensorTower API and generate comprehensive Markdown reports. Accept App Store IDs and 2-letter country codes as input, fetch data for every app-country combination, and produce individual per-app reports plus a cross-app summary.

## Workflow

### Step 1: Collect Input

Obtain from the user:
- **App Store IDs** — numeric IDs (e.g., `544007664` for YouTube)
- **Country codes** — 2-letter ISO codes (e.g., `us`, `gb`, `de`)

If the user provides app names instead of IDs, ask for the numeric App Store IDs.

### Step 2: Fetch Data

Use the bundled fetch script to retrieve data for all app-country combinations:

```bash
bash scripts/fetch_app_data.sh --ids "ID1,ID2" --countries "us,gb,de" --output ./sensortower_data
```

This creates a directory structure with one JSON file per app-country pair:

```
sensortower_data/
├── {app_id_1}/
│   ├── us.json
│   ├── gb.json
│   └── de.json
└── {app_id_2}/
    ├── us.json
    ├── gb.json
    └── de.json
```

**Alternative (if the script cannot be executed):** Fetch each URL individually using WebFetch:

```
https://app.sensortower.com/api/ios/apps/{app_id}?country={country_code}
```

Iterate over every combination of app IDs and country codes. Extract the relevant JSON data from each response.

### Step 3: Read and Parse Data

Read each JSON file from the output directory. For API response field reference, consult `references/api-response-schema.md`.

Key data points to extract per app-country combination:
- **Identity**: `name`, `publisher_name`, `publisher_country`, `categories`
- **Ratings**: `rating`, `rating_count`, `rating_breakdown`, `featured_reviews`
- **Monetization**: `price`, `has_in_app_purchases`, `top_in_app_purchases`, `worldwide_last_month_revenue`, `worldwide_last_month_downloads`
- **Technical**: `current_version`, `file_size`, `minimum_os_version`, `supported_languages`
- **Rankings**: `category_rankings` (by device and category)
- **Availability**: `available_countries`, `top_countries`, `release_date`, `recent_release_date`
- **Competition**: `related_apps`
- **History**: `versions` (recent entries)
- **Description**: `description.full_description`, `description.subtitle`, `description.app_summary`

### Step 4: Download and Analyze US Screenshots

Before generating any reports, download and visually analyze the App Store screenshots for each app. This step is **mandatory** — reports must not be generated until screenshot analysis is complete.

1. **Extract screenshot URLs** from the US JSON response (`us.json`). The `screenshots` field contains device-specific URL arrays. Use `iphone` screenshots as the primary source; fall back to `ipad` if iPhone screenshots are unavailable.
2. **Download each screenshot** using WebFetch or the appropriate tool. Store or reference them locally for analysis.
3. **Visually analyze every screenshot** to identify:
   - **App Positioning** — How the app presents itself to users: its core value proposition, target audience, visual branding style, tone (professional, playful, premium, etc.), and the key message communicated through the screenshot sequence as a whole.
   - **Highlighted Features** — Specific features, capabilities, and use cases showcased in each screenshot. Note the order of presentation (what comes first is prioritized by the developer), UI patterns, and any unique selling points emphasized.
4. **Compile findings** into two dedicated report sections (see report template): `Positioning (from Screenshots)` and `Key Features (from Screenshots)`.

If US screenshots are unavailable (empty or missing `screenshots` field), note this in the report and skip the screenshot-based sections.

### Step 5: Generate Individual Reports

Save all generated report files to the **root directory** of the current project (the working directory where the skill was invoked). Do not create subdirectories for reports.

For each app, generate a Markdown report file following the template in `references/report-templates.md`.

Filename convention: `{app_name}_{app_id}.md` (lowercase, spaces replaced with underscores), placed in the root directory.

Each report consolidates data from all queried countries into a single document with:
- App overview and metadata
- Rating distribution and featured reviews
- Monetization analysis (pricing, IAPs, estimated revenue)
- Per-country comparison (ratings, rankings, pricing)
- Competitive landscape from related apps
- Recent version history
- Full app description (HTML tags stripped)

### Step 6: Generate Summary Report

Generate a summary report only when analyzing **more than one app**. Follow the summary template in `references/report-templates.md`.

Filename: `summary.md` (in the root directory, alongside the individual reports).

The summary provides:
- Side-by-side comparison table of all apps
- Rankings by rating, downloads, and revenue
- Monetization strategy comparison
- Cross-country rating analysis
- Update frequency comparison
- Shared competitive landscape (related apps appearing for multiple analyzed apps)
- Actionable recommendations based on the data

### Step 7: Present Results

Inform the user where the report files have been saved. Provide a brief verbal summary highlighting:
- Total apps analyzed and countries covered
- Standout findings (highest/lowest rated, most downloaded, revenue leaders)
- Notable cross-country differences
- Any failed data fetches

## Data Formatting Rules

- Timestamps (milliseconds) → `YYYY-MM-DD` format
- Large numbers → comma-separated (e.g., `1,234,567`)
- Revenue (cents) → divide by 100, prefix with `$`, 2 decimal places
- File size (bytes) → divide by 1,048,576, show as MB
- Percentages → 1 decimal place
- Missing/null values → `N/A`
- HTML in descriptions → strip tags, preserve text content

## Additional Resources

### Reference Files

- **`references/api-response-schema.md`** — Complete SensorTower API response field documentation with types, descriptions, and data interpretation notes
- **`references/report-templates.md`** — Detailed Markdown templates for individual app reports and multi-app summary reports, including formatting guidelines

### Scripts

- **`scripts/fetch_app_data.sh`** — Bash script to batch-fetch SensorTower data for all app-country combinations. Supports `--ids`, `--countries`, and `--output` arguments. Includes rate limiting and error reporting.
