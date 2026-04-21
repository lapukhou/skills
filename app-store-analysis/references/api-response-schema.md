# FoxData iOS App API Response Schema

API endpoint: `https://platform.foxdata.com/apiv1/ap-api/dashboard/as/appInfo/{app_id}?id={app_id}&region={REGION}&imageWidth=1200`

- `region` must be uppercase (e.g., `US`, `GB`, `DE`).
- Response wrapper: `{ "code": 200, "msg": "Success", "data": { ... } }`. All fields below live under `data`.

## Key Fields for Analysis

### Response Envelope

| Field | Type | Description |
|---|---|---|
| `code` | integer | `200` on success |
| `msg` | string | `"Success"` on success |
| `data` | object | Payload — all fields below are nested here |

### App Identity

| Field | Type | Description |
|---|---|---|
| `id` | string | App Store numeric ID |
| `name` | string | App display name |
| `subTitle` | string | App subtitle / short tagline |
| `icon` | string | App icon image URL |
| `developer` | string | Developer name |
| `sellerName` | string | Seller entity name |
| `haveArtistChange` | boolean | Whether the publisher/artist has changed historically |
| `packageName` | string | Bundle identifier (e.g., `mg.WaykUp`) |
| `storeUrl` | string | Canonical App Store URL |
| `supportUrl` | string | Support page URL |
| `appPrivacyPolicyUrl` | string | Privacy policy URL |
| `store` | string | Always `"as"` for App Store |
| `region` | string | Queried region code (uppercase) |

### Description & Content

| Field | Type | Description |
|---|---|---|
| `describe` | string | Full app description (plain text with `\n` line breaks) |
| `promotionalText` | string\|null | Promotional text (often null) |
| `versionNotes` | string | Release notes for the current version |
| `contentRatingsBySystem` | string | Age rating (e.g., `"4+"`, `"12+"`, `"17+"`) |
| `language` | array[string] | Supported language names (e.g., `["English"]`) |
| `languageNum` | integer | Count of supported languages |

### Ratings

FoxData does not return per-star breakdown, rating count, or featured reviews.

| Field | Type | Description |
|---|---|---|
| `avgRating` | float | Average rating across all versions (e.g., `4.77`) |
| `storeRating` | float | Current store-displayed rating (e.g., `4.8`) |
| `visibilityScore` | integer | FoxData's visibility score (0–100) |

### Pricing & Monetization

| Field | Type | Description |
|---|---|---|
| `appPrice` | float | Numeric price (0.0 = free) |
| `priceFormatted` | string | Formatted price (e.g., `"$0.00"`) |
| `free` | boolean | Whether the app is free |
| `inAppPurchases` | array | Each entry has `name` and `price` (e.g., `"$9.99"`) |
| `inAppPurchasesSize` | integer | Count of in-app purchases |

### Downloads

| Field | Type | Description |
|---|---|---|
| `downloadCount` | integer\|null | Download count (often `null` — FoxData rarely exposes this) |

FoxData does not return monthly revenue or download estimates.

### Technical Details

| Field | Type | Description |
|---|---|---|
| `version` | string | Current version string |
| `size` | integer | App size in bytes |
| `requirementsString` | string | OS/device requirements (e.g., `"Requires iOS 17 or later..."`) |
| `appleWatchSupported` | boolean | Whether Apple Watch is supported |
| `familyShareEnabledDate` | string | ISO date when Family Sharing was enabled |

### Categories & Tags

| Field | Type | Description |
|---|---|---|
| `category` | string | Slash-joined category names (e.g., `"Health & Fitness/Lifestyle"`) |
| `categoryId` | string | Primary category ID |
| `categoryIdList` | array[string] | All category IDs |
| `sumCategory` | array | Each entry: `{ main: { name, id }, sub: { name, id } }` |
| `tags` | array | Each tag: `{ tagId, tagName }` — FoxData's topical tags |

FoxData does not return Top Free / Top Grossing category rankings in this endpoint.

### Release & Availability

| Field | Type | Description |
|---|---|---|
| `lastUpdateTime` | integer | Last update timestamp (milliseconds) |
| `releaseDate` | string | Original release date (string; often `"-"`) |
| `releaseDateSt` | string\|null | Release date (alt) |
| `firstVersionDateSt` | string\|null | First version date (alt) |
| `status` | string | e.g., `"ONLINE"`, `"OFFLINE"` |
| `statusTime` | integer\|null | Status change timestamp |
| `isTracked` | boolean | Whether FoxData is tracking the app |
| `isSubscription` | boolean\|null | Whether it's a subscription app |
| `isCompetitor` | boolean\|null | FoxData-marked competitor flag |
| `activities` | array | Marketing activities currently running |
| `inActivity` | boolean | Whether currently in an activity |

FoxData does not return a list of available countries in this endpoint.

### Related Apps

FoxData's `appInfo` endpoint does not return related/competing apps. Skip the "Competitive Landscape" report section when only this endpoint is used.

### Version History

| Field | Type | Description |
|---|---|---|
| `version` | string | Current version only |
| `versionNotes` | string | Notes for the current version |

FoxData's `appInfo` endpoint does not return a full version history array.

### Media

| Field | Type | Description |
|---|---|---|
| `screenshot` | object | Full-size screenshots keyed by device: `iphone`, `ipad`, `iphone65`, `iphoneD74`, `appleWatch`, `mac` |
| `screenshotThumb` | object | Thumbnail versions (same device keys) |
| `videos` | array\|null | Preview videos (if any) |

Use `screenshot.iphone` first; fall back to `screenshot.ipad`, `screenshot.iphone65`, or `screenshot.iphoneD74` when empty.

### Server Timestamp

| Field | Type | Description |
|---|---|---|
| `ts` | integer | Response timestamp (milliseconds) |
| `tsFormat` | string | Response timestamp (ISO-8601) |

## Reviews Endpoint (POST)

Endpoint: `POST https://platform.foxdata.com/apiv1/ap-api/comments/v2/page`

- Content-Type: `application/json`
- Requires a browser-like `User-Agent`; `python-urllib/*` is rejected with HTTP 403. Always send Chrome/Safari UA.

### Request Body

```json
{
  "appId": "6758021281",
  "region": "US",
  "store": "AS",
  "lastTs": null,
  "pageSize": 1000,
  "keywords": "",
  "starList": [1, 2, 3, 4, 5],
  "reply": null,
  "deleted": null,
  "startTime": 1761000000,
  "endTime": null,
  "type": "NEWEST",
  "currPage": 1,
  "lang": "en-GB"
}
```

| Field | Type | Notes |
|---|---|---|
| `appId` | string | App Store numeric ID |
| `region` | string | Uppercase ISO (e.g., `US`) |
| `store` | string | `"AS"` for App Store |
| `lastTs` | int\|null | Cursor — use `null` for first page |
| `pageSize` | integer | Max observed to work: `1000` |
| `keywords` | string | Empty string for no filter |
| `starList` | array[int] | Subset of `[1,2,3,4,5]` — which star ratings to include |
| `reply` | bool\|null | Filter by developer-reply presence |
| `deleted` | bool\|null | Filter for deleted reviews |
| `startTime` | int\|null | **Unix seconds** (NOT milliseconds). Filter reviews with `commentTime >= startTime`. |
| `endTime` | int\|null | Unix seconds |
| `type` | string | `"NEWEST"` (other values untested) |
| `currPage` | integer | 1-based |
| `lang` | string | Response metadata language (`en-GB`, etc.); does not translate review content |

### Response

```json
{
  "code": 200,
  "msg": "Success",
  "data": {
    "totalCount": 242,
    "pageSize": 1000,
    "totalPage": 1,
    "currPage": 1,
    "list": [ ... ]
  }
}
```

### Review Object (each item in `data.list`)

| Field | Type | Description |
|---|---|---|
| `commentId` | string | Unique review ID |
| `observerName` | string | Reviewer username |
| `rating` | integer | Star rating (1–5) |
| `title` | string | Review title |
| `content` | string | Review body (plain text with `\n`) |
| `commentTime` | integer | **Unix seconds** (NOT milliseconds) |
| `ts` | string | ISO-8601 UTC timestamp |
| `asVersion` | string | App Store app version the review was posted against |
| `gpVersion` | string\|null | Google Play version (null for iOS) |
| `reply` | object\|null | Developer reply (if any) |
| `helpfulCount` | integer\|null | Helpful votes (often null) |
| `deleted` | boolean | Whether the review was deleted |

### Interpretation Notes

- `commentTime` is in **seconds** — divide by 1 (not 1000) to get a Unix timestamp. This differs from `lastUpdateTime` / `ts` in the `appInfo` endpoint, which are in milliseconds.
- `startTime` honors unix seconds. To fetch the last 6 months: `startTime = int(now - 6*30*86400)`.
- `totalCount` reflects the filtered total after applying `starList` + `startTime` + `endTime`.
- Pagination is 1-based via `currPage`. Stop when `currPage >= totalPage` or `list` is empty.
- Developer replies in `reply` are typically null but can contain `{ content, replyTime }` if the developer responded.

## Notes on Data Interpretation

- **Timestamps**: `lastUpdateTime`, `ts`, and `statusTime` are in milliseconds since Unix epoch. Convert with: `date -d @$((timestamp / 1000))`.
- **File size**: `size` is in bytes. Divide by 1,048,576 for megabytes.
- **Region casing**: FoxData expects uppercase region codes. Normalize any input (`us` → `US`) before querying.
- **Missing data vs. SensorTower**: FoxData's `appInfo` endpoint does NOT provide rating counts, star-level breakdown, featured reviews, category rankings, worldwide monthly downloads/revenue, related apps, or full version history. Report sections that depend on those fields must be omitted or marked `N/A`.
- **Regional variance**: The `appInfo` payload is largely region-agnostic for core metadata. Screenshots, price, descriptions, and IAP labels may vary by region. Do not assume rankings differ by region (no ranking data is returned).
- **Tags**: `tags` is FoxData's topical taxonomy — useful for positioning analysis but separate from App Store categories.
