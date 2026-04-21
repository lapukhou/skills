# Report Template

This skill produces exactly one Markdown report per run (one app at a time). Save it **inside the per-app folder** at `{app_id}-{slug}/rpt_YYYYMMDD_<regions>.md`, where:

- `YYYYMMDD` is today's UTC date (matches the `ss_` / `ic_` stamps on screenshots and icons).
- `<regions>` is every 2-letter region code the analysis covered, lowercase, separated by `_`, **in the order the user specified them** (not alphabetical).

Examples: `rpt_20260420_us.md` for US-only, `rpt_20260420_us_br_gb.md` for US + Brazil + UK in that order.

`{app_id}-{slug}` is the folder name established by `fetch_app_data.sh` — e.g., `6758021281-wayk-alarm-clock-to-wake-up/`. Do not place reports in the working root — the per-app folder holds every artifact for that app (appinfo JSON, reviews JSON, downloaded screenshots, and this report).

```markdown
# {App Name} — App Intelligence Report

> **App ID:** {app_id} | **Publisher:** {developer} | **Report Date:** {today}

## Overview

| Metric | Value |
|---|---|
| Publisher | {developer} |
| Seller | {sellerName} |
| Bundle ID | {packageName} |
| Category | {category} |
| Content Rating | {contentRatingsBySystem} |
| Current Version | {version} |
| App Size | {size_mb} MB |
| Requirements | {requirementsString} |
| Price | {priceFormatted} |
| Has In-App Purchases | {yes/no — based on inAppPurchasesSize > 0} |
| Last Updated | {lastUpdateTime → YYYY-MM-DD} |
| Supported Languages | {languageNum} ({language joined by comma}) |
| Apple Watch Support | {appleWatchSupported} |
| Store Status | {status} |
| Visibility Score | {visibilityScore}/100 |
| Store URL | {storeUrl} |

## Positioning (from Screenshots)

Analysis of how the app positions itself based on its US App Store screenshots:

- **Value Proposition:** {core_value_proposition — the main promise or benefit communicated}
- **Target Audience:** {inferred_target_audience — who the screenshots are designed to attract}
- **Visual Style & Tone:** {branding_description — e.g., minimalist, vibrant, professional, playful}
- **Key Message:** {overall_narrative — what story the screenshot sequence tells as a whole}

{Additional positioning observations and insights}

## Key Features (from Screenshots)

Features and capabilities highlighted in the US App Store screenshots, listed in order of appearance (developer-prioritized order):

| # | Feature | Description |
|---|---|---|
| 1 | {feature_name} | {what_the_screenshot_shows_about_this_feature} |
| 2 | {feature_name} | {description} |
| ... | ... | ... |

**Unique Selling Points:** {notable_differentiators_visible_in_screenshots}

**UI Patterns:** {notable_UI_design_patterns_observed}

> *Note: This section is based on visual analysis of US App Store screenshots. If screenshots were unavailable, this section is omitted.*

## Ratings

| Metric | Value |
|---|---|
| Average Rating (All Versions) | {avgRating}/5 |
| Store Rating (Current) | {storeRating}/5 |
| Visibility Score | {visibilityScore}/100 |

> *Note: FoxData's `appInfo` endpoint does not provide overall rating count or per-star breakdown. The Reviews section below fills this gap for the last 6 months.*

## User Reviews (Last 6 Months)

Source: FoxData `comments/v2/page` endpoint, `starList=[1,2,3,4,5]`, `startTime = now − 6 months`.

> **Window:** {cutoff_date} → {today} | **Total in window:** {count_collected} | **Regions:** {region_list}

### Per-Region Summary

| Region | Reviews in Window | Avg Rating | 5★ | 4★ | 3★ | 2★ | 1★ |
|---|---|---|---|---|---|---|---|
| US | 242 | 3.24 | 121 (50.0%) | 5 (2.1%) | 9 (3.7%) | 26 (10.7%) | 81 (33.5%) |

Compute:
- **Avg rating** = mean of `rating` across all reviews in window
- **Star counts** = count of each `rating` value; **%** = count ÷ total in window × 100

### Rating Distribution (across all queried regions)

| Stars | Count | Percentage |
|---|---|---|
| 5 | {count} | {pct}% |
| 4 | {count} | {pct}% |
| 3 | {count} | {pct}% |
| 2 | {count} | {pct}% |
| 1 | {count} | {pct}% |

### Reviews by App Version

Group reviews by `asVersion` to see whether complaints cluster in specific releases.

| Version | Review Count | Avg Rating | % 1★ |
|---|---|---|---|
| {asVersion} | {n} | {avg}/5 | {pct_1star}% |

### Themes & Sentiment

Read all review content in the window and extract recurring themes. Use exact quotes (may truncate long ones with `…`).

#### Praise (from 4–5★ reviews)

Identify 3–5 recurring themes. For each:
- **{Theme label}** — {one-line description}
  > *"{representative quote}"* — {observerName}, {rating}★, {date}

#### Complaints (from 1–2★ reviews)

Identify 3–5 recurring themes. For each:
- **{Theme label}** — {one-line description}
  > *"{representative quote}"* — {observerName}, {rating}★, {date}

#### Feature Requests & Suggestions

Extract explicit asks from any rating tier:
- {request summary} ({count} mentions)

### Notable Reviews

Pick 3 positive + 3 negative standouts — most detailed, most representative, or mentioning recurring themes. Include the full `content` (truncate at ~600 chars with `…`):

> ★★★★★ **"{title}"** — {observerName}, v{asVersion}, {commentTime → YYYY-MM-DD}
>
> {content}

> ★ **"{title}"** — {observerName}, v{asVersion}, {commentTime → YYYY-MM-DD}
>
> {content}

### Takeaways

- **Most common complaint:** {one line}
- **Most praised feature:** {one line}
- **Product gap surfaced by reviews:** {one line}
- **Pricing/monetization sentiment:** {one line — users often mention paywalls, subscription cost, trial length}
- **Version-specific issues:** {note if complaints cluster in a particular `asVersion`}

> *Note: If `count_collected == 0`, the app has no reviews in the last 6 months and this section is replaced with a single line stating so.*

## Monetization

### Pricing: {priceFormatted}

- **Is Free:** {free}
- **In-App Purchases:** {inAppPurchasesSize} items

### In-App Purchases

| Product | Price |
|---|---|
| {iap.name} | {iap.price} |

> *Note: FoxData does not provide monthly revenue or download estimates in this endpoint.*

## Tags & Topical Categorization

FoxData topical tags (separate from App Store categories):

- {tag.tagName}
- ...

## Country / Region Analysis

For each queried region, include a subsection:

### {Region Name} ({region_code})

| Metric | Value |
|---|---|
| Price | {priceFormatted} |
| Store Rating | {storeRating}/5 |
| Avg Rating | {avgRating}/5 |
| Visibility Score | {visibilityScore}/100 |
| Status | {status} |
| Last Update | {lastUpdateTime → YYYY-MM-DD} |

Call out any cross-region differences in pricing, IAPs, screenshots, or subtitle copy.

## Current Version

| Field | Value |
|---|---|
| Version | {version} |
| Release Notes | {versionNotes} |
| Last Update | {lastUpdateTime → YYYY-MM-DD} |

> *Note: FoxData does not return a full version history list from this endpoint.*

## App Description

**Subtitle:** {subTitle}

{describe — preserve line breaks, no HTML stripping needed (FoxData returns plain text)}
```

## Formatting Guidelines

- Convert timestamps from milliseconds to human-readable dates (YYYY-MM-DD format).
- Format large numbers with commas (e.g., 1,234,567).
- Round monetary values to 2 decimal places.
- Round percentages to 1 decimal place.
- Preserve `\n` line breaks in `describe`; no HTML stripping needed (FoxData returns plain text).
- Use "N/A" for null or unavailable fields.
- Sort regions alphabetically in comparison tables.
- For size in bytes, divide by 1,048,576 to get MB (1 decimal place).
- For IAP prices, keep the formatted string FoxData returns (e.g., `"$9.99"`).
