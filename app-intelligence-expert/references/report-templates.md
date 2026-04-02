# Report Templates

## Individual App Report Template

Generate one MD file per app. Filename: `{app_name}_{app_id}.md` (spaces replaced with underscores, lowercase).

```markdown
# {App Name} — App Intelligence Report

> **App ID:** {app_id} | **Publisher:** {publisher_name} | **Report Date:** {today}

## Overview

| Metric | Value |
|---|---|
| Publisher | {publisher_name} ({publisher_country}) |
| Category | {primary_category} |
| Content Rating | {content_rating} |
| Current Version | {current_version} |
| App Size | {file_size_mb} MB |
| Min iOS Version | {minimum_os_version} |
| Price | {price_string} |
| Has In-App Purchases | {yes/no} |
| Release Date | {release_date} |
| Last Updated | {recent_release_date} |
| Supported Languages | {count} languages |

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

## Ratings & Reviews

### Overall Rating: {rating}/5 ({rating_count} ratings)

#### Rating Distribution

| Stars | Count | Percentage |
|---|---|---|
| 5 | {5_star_count} | {5_star_pct}% |
| 4 | {4_star_count} | {4_star_pct}% |
| 3 | {3_star_count} | {3_star_pct}% |
| 2 | {2_star_count} | {2_star_pct}% |
| 1 | {1_star_count} | {1_star_pct}% |

### Featured Reviews

For each featured review, include:

> **"{review_title}"** — {username} ({rating} stars, v{version}, {date})
>
> {review_content}

## Monetization

### Pricing: {price_string}

### Estimated Monthly Performance (Worldwide)

| Metric | Value |
|---|---|
| Downloads | {worldwide_last_month_downloads} |
| Revenue | ${worldwide_last_month_revenue} |

### Top In-App Purchases

| Product | Price | Duration |
|---|---|---|
| {iap_name} | {iap_price} | {iap_duration or "One-time"} |

## Country Analysis

### Availability

- Available in {available_countries_count} countries
- Top countries: {top_countries_list}

### Per-Country Data

For each queried country, include a subsection:

#### {Country Name} ({country_code})

| Metric | Value |
|---|---|
| Rating | {rating}/5 ({rating_count} ratings) |
| Price | {local_price} |
| Category Ranking (iPhone, Free) | #{rank} |
| Category Ranking (iPhone, Grossing) | #{rank} |
| Category Ranking (iPad, Free) | #{rank} |
| Category Ranking (iPad, Grossing) | #{rank} |

Include ranking data only when available (non-null).

## Category Rankings

Summarize best rankings across all queried countries in a comparison table:

| Country | Device | Top Free Rank | Top Grossing Rank |
|---|---|---|---|
| {country} | iPhone | #{rank} | #{rank} |
| {country} | iPad | #{rank} | #{rank} |

## Competitive Landscape

List related/competing apps:

| App | Publisher | Rating | Rating Count |
|---|---|---|---|
| {related_app_name} | {publisher} | {rating}/5 | {count} |

## Version History (Recent)

List the 10 most recent versions:

| Version | Release Date |
|---|---|
| {version} | {date} |

## App Description

Include the subtitle and full description (cleaned of HTML tags).

**Subtitle:** {subtitle}

{full_description_cleaned}
```

## Summary Report Template

Generate only when analyzing more than one app. Filename: `summary.md`.

```markdown
# App Intelligence Summary Report

> **Apps Analyzed:** {count} | **Countries:** {country_list} | **Report Date:** {today}

## Apps Overview

| App | Publisher | Category | Rating | Rating Count | Price | Downloads/mo | Revenue/mo |
|---|---|---|---|---|---|---|---|
| {name} | {publisher} | {category} | {rating}/5 | {count} | {price} | {downloads} | ${revenue} |

## Key Findings

### Top Performers

#### By Rating
Rank apps by average rating (highest first). Note apps with significantly different ratings across countries.

#### By Downloads
Rank apps by estimated monthly downloads.

#### By Revenue
Rank apps by estimated monthly revenue.

### Monetization Comparison

| App | Price | IAP | Est. Revenue/mo | Revenue Model |
|---|---|---|---|---|
| {name} | {price} | {yes/no} | ${revenue} | {Free+IAP / Paid / Free} |

### Rating Comparison Across Countries

| App | {country_1} | {country_2} | {country_3} | Average |
|---|---|---|---|---|
| {name} | {rating}/5 | {rating}/5 | {rating}/5 | {avg}/5 |

### Category Rankings Comparison

Compare ranking positions across queried countries for all apps.

### Content & Audience

| App | Content Rating | Min iOS | Languages | Size |
|---|---|---|---|---|
| {name} | {rating} | {ios_ver} | {lang_count} | {size_mb} MB |

### Update Frequency

| App | Last Updated | Versions (last 12 months) | Avg Update Interval |
|---|---|---|---|
| {name} | {date} | {count} | {avg_days} days |

## Competitive Landscape

Identify overlapping related apps across analyzed apps. Highlight any apps that appear as competitors to multiple analyzed apps.

## Recommendations

Based on the data analysis, provide actionable insights:
- Which apps have the strongest market position and why
- Notable differences in country-level performance
- Monetization strategy observations
- Areas where individual apps could improve (based on ratings, reviews, competitive position)
```

## Formatting Guidelines

- Convert all timestamps from milliseconds to human-readable dates (YYYY-MM-DD format).
- Format large numbers with commas (e.g., 1,234,567).
- Round monetary values to 2 decimal places.
- Round percentages to 1 decimal place.
- Clean HTML tags from descriptions.
- Use "N/A" for null or unavailable fields.
- Sort countries alphabetically in comparison tables.
- For revenue in cents, divide by 100 and prefix with `$`.
