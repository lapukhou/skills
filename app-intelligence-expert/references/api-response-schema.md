# SensorTower iOS App API Response Schema

API endpoint: `https://app.sensortower.com/api/ios/apps/{app_id}?country={country_code}`

## Key Fields for Analysis

### App Identity

| Field | Type | Description |
|---|---|---|
| `app_id` | integer | App Store numeric ID |
| `name` | string | App display name |
| `os` | string | Always `"ios"` |
| `icon_url` | string | App icon image URL |
| `publisher_name` | string | Developer/publisher name |
| `publisher_id` | integer | Publisher numeric ID |
| `publisher_country` | string | Publisher country code |
| `website_url` | string | App website |
| `support_url` | string | Support page URL |

### Description & Content

| Field | Type | Description |
|---|---|---|
| `description.full_description` | string | Full app description (HTML-formatted) |
| `description.app_summary` | string | AI-generated summary with stats and rankings |
| `description.subtitle` | string | App subtitle (short tagline) |
| `description.promo_text` | string | Promotional text (often empty) |
| `content_rating` | string | Age rating (e.g., `"4+"`, `"13+"`, `"17+"`) |
| `language` | string | Primary language code |

### Ratings & Reviews

| Field | Type | Description |
|---|---|---|
| `rating` | float | Average star rating (e.g., `4.677`) |
| `rating_count` | integer | Total number of ratings |
| `rating_breakdown` | array[5] | Count of ratings per star (index 0=1-star, index 4=5-star) |
| `featured_reviews` | array | Sample reviews with `content`, `rating`, `title`, `username`, `date`, `version`, `tags` |

### Pricing & Monetization

| Field | Type | Description |
|---|---|---|
| `price.value` | integer | Price in subunits (0 = free) |
| `price.currency` | string | Currency code (e.g., `"USD"`) |
| `price.string_value` | string | Formatted price (e.g., `"$0.00"`) |
| `has_in_app_purchases` | boolean | Whether app has IAPs |
| `top_in_app_purchases` | object | IAPs by country, each with `name`, `price`, `duration`, `iap_id` |

### Downloads & Revenue

| Field | Type | Description |
|---|---|---|
| `worldwide_last_month_downloads.value` | integer | Estimated worldwide downloads last month |
| `worldwide_last_month_revenue.value` | integer | Estimated worldwide revenue last month (in cents) |
| `worldwide_last_month_revenue.currency` | string | Revenue currency |

### Technical Details

| Field | Type | Description |
|---|---|---|
| `current_version` | string | Latest app version |
| `file_size` | integer | App size in bytes |
| `minimum_os_version` | string | Minimum iOS version |
| `supported_languages` | array | Array of language codes |

### Categories & Rankings

| Field | Type | Description |
|---|---|---|
| `categories` | array | Objects with `name` and `id` fields |
| `category_rankings` | object | Nested rankings by device (ipad/iphone) with `top_free`, `top_grossing`, `top_paid` subnodes containing category-specific rank integers |

### Release & Availability

| Field | Type | Description |
|---|---|---|
| `release_date` | integer | Original release timestamp (milliseconds) |
| `recent_release_date` | integer | Most recent update timestamp (milliseconds) |
| `country_release_date` | integer | Release date in queried country (milliseconds) |
| `worldwide_release_date` | integer | Worldwide release timestamp (milliseconds) |
| `country` | string | Queried country code |
| `top_countries` | array | Top countries by usage |
| `valid_countries` | array | All valid country codes |
| `available_countries` | array | Countries where app is available |
| `release_status` | string | e.g., `"REGIONAL_RELEASE"`, `"WORLDWIDE_RELEASE"` |
| `active` | boolean | Whether app is still active |
| `store_removal_date` | integer/null | Removal date if pulled from store |

### Related Apps

| Field | Type | Description |
|---|---|---|
| `related_apps` | array | Competing apps with `app_id`, `name`, `publisher_name`, `rating`, `rating_count`, `icon_url` |

### Version History

| Field | Type | Description |
|---|---|---|
| `versions` | array | All versions with `date` (ms timestamp) and `value` (version string) |

### Advertising

| Field | Type | Description |
|---|---|---|
| `advertised_on_any_network` | object | Whether the app runs ad campaigns |

### Media

| Field | Type | Description |
|---|---|---|
| `screenshots` | object | Device-specific screenshot URL arrays (iphone, ipad, etc.) |
| `trailers` | object | Device-specific video trailers with preview image and stream URL |
| `feature_graphic` | string | Promotional banner image URL |

## Notes on Data Interpretation

- **Timestamps**: All date fields are in milliseconds since Unix epoch. Convert with: `date -d @$((timestamp / 1000))`
- **Revenue values**: `worldwide_last_month_revenue.value` is in cents (subunits). Divide by 100 for dollar amount.
- **File size**: In bytes. Divide by 1,048,576 for megabytes.
- **Rating breakdown**: Array of 5 integers where index 0 = 1-star count, index 4 = 5-star count.
- **Country-specific data**: Rankings, IAPs, and some metadata vary by queried country code.
- **Related apps**: Useful for competitive analysis. Contains ratings and publisher info for comparison.
