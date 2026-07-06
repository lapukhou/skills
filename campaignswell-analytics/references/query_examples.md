# Query Examples

Worked examples mapping common business questions to tool calls.

**Parameter naming reference:**

- `dimensions` — group-by column names
- `metrics` — metric column names to aggregate
- `dateRange` — [startDate, endDate] in YYYY-MM-DD
- `dateScale` — cohort date grouping ("day", "week", "month", etc.)
- `dimensionsFilters` — `[{ "id": "column", "values": ["val1", "val2"] }]`
- `metricsFilters` — `[{ "id": "column", "values": [min, max] }]`
- `sort` — `[{ "name": "column", "value": "ASC" | "DESC" }]`
- `pageSize` — rows per page
- `probabilisticAttribution` — always `true`
- `lifetime` — cohort window days (default 365)

---

## "What campaigns should I stop / scale?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["campaign_name", "media_source"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "cpi",
      "p_roi",
      "p_profit",
      "subscriber_to_paid_rate"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "metricsFilters": [
      { "id": "spend_base_currency", "values": [500, 1000000000] }
    ],
    "sort": [{ "name": "spend_base_currency", "value": "DESC" }],
    "pageSize": 50,
    "probabilisticAttribution": true
  }
}
```

Interpretation:

- **Stop:** p_roi < -0.3 AND cohort is 30+ days old AND spend > $1k
- **Scale:** p_roi > 0.5 AND spend > $5k
- **Hold:** p_roi between -0.3 and +0.2 with spend < $2k — needs more data

---

## "Total spend and revenue for a period"

```json
{
  "tool": "get_cmp_total",
  "arguments": {
    "organizationId": "<org-id>",
    "metrics": [
      "installs",
      "spend_base_currency",
      "rc_revenue_net_base_currency",
      "ad_revenue_net_base_currency",
      "p_roi",
      "p_profit"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "probabilisticAttribution": true
  }
}
```

---

## "Compare media sources — where should we put more budget?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["media_source"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "cpi",
      "cpa_subscriber",
      "p_ltv_install",
      "p_roi"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "metricsFilters": [
      { "id": "spend_base_currency", "values": [500, 1000000000] }
    ],
    "sort": [{ "name": "p_roi", "value": "DESC" }],
    "probabilisticAttribution": true
  }
}
```

---

## "iOS vs Android performance on Facebook"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["platform"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "cpi",
      "subscribers_all",
      "cpa_subscriber",
      "p_ltv_install",
      "p_roi"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "dimensionsFilters": [{ "id": "media_source", "values": ["Facebook Ads"] }],
    "probabilisticAttribution": true
  }
}
```

---

## "Which countries have the best LTV?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["country_code"],
    "metrics": [
      "installs",
      "cpi",
      "p_ltv_install",
      "install_to_subscribe_cvr",
      "p_roi"
    ],
    "dateRange": ["2025-01-01", "2025-05-31"],
    "metricsFilters": [{ "id": "installs", "values": [500, 100000000] }],
    "sort": [{ "name": "p_ltv_install", "value": "DESC" }],
    "pageSize": 30,
    "probabilisticAttribution": true
  }
}
```

---

## "Weekly cohort trend — is acquisition quality improving?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["cohort_dt"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "cpi",
      "install_to_subscribe_cvr",
      "p_ltv_install"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "dateScale": "week",
    "sort": [{ "name": "cohort_dt", "value": "ASC" }],
    "probabilisticAttribution": true
  }
}
```

---

## "Refund rate by product — quality check"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["product_name", "intro_offer_type"],
    "metrics": [
      "subscribers_all",
      "rc_payers",
      "rc_revenue_net_base_currency",
      "rc_refund_rate"
    ],
    "dateRange": ["2025-01-01", "2025-05-31"],
    "metricsFilters": [{ "id": "subscribers_all", "values": [100, 100000000] }],
    "sort": [{ "name": "rc_refund_rate", "value": "DESC" }],
    "probabilisticAttribution": true
  }
}
```

Use a window ending ≥60 days before today so refund events have time to arrive.

---

## "D7 payer rate trend — early quality signal"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["cohort_dt", "media_source"],
    "metrics": ["installs", "rc_payers_d7", "rc_revenue_net_base_currency_d7"],
    "dateRange": ["2025-03-01", "2025-06-30"],
    "dateScale": "week",
    "sort": [{ "name": "cohort_dt", "value": "ASC" }],
    "probabilisticAttribution": true
  }
}
```

D7 payer rate = `rc_payers_d7 / installs`. If dropping week-over-week, acquisition quality is declining before you see it in p_roi.

---

## "Which creatives are performing best on Meta / TikTok?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["ad_name", "ad_id", "media_source"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "cpi",
      "rc_payers_d7",
      "p_ltv_install",
      "p_roi"
    ],
    "dateRange": ["2025-04-01", "2025-07-31"],
    "dimensionsFilters": [
      { "id": "media_source", "values": ["Meta Ads", "TikTok for Business"] }
    ],
    "metricsFilters": [
      { "id": "spend_base_currency", "values": [200, 1000000000] }
    ],
    "sort": [{ "name": "p_ltv_install", "value": "DESC" }],
    "pageSize": 50,
    "probabilisticAttribution": true
  }
}
```

Sort by `p_ltv_install` not `cpi`. `rc_payers_d7` is the best early signal for creative quality.

---

## "pROAS forecasting — when do campaigns break even?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["campaign_name", "media_source"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "p_roas_30",
      "p_roas_90",
      "p_roas_180",
      "p_roas_365",
      "p_roas_1095"
    ],
    "dateRange": ["2025-01-01", "2025-05-31"],
    "metricsFilters": [
      { "id": "spend_base_currency", "values": [1000, 1000000000] }
    ],
    "sort": [{ "name": "p_roas_365", "value": "DESC" }],
    "pageSize": 30,
    "probabilisticAttribution": true
  }
}
```

Interpretation: pROAS = 1.0 means break-even.

- `p_roas_30 > 1.0` → already profitable within 1 month (scale immediately)
- `p_roas_180 > 1.0` → profitable at 6 months (healthy subscription business)
- `p_roas_365 > 1.0` → profitable at 1 year (acceptable for high-LTV products)
- `p_roas_1095 < 1.0` → never profitable even at 3 years → pause

---

## "Subscription funnel by media source"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["media_source"],
    "metrics": [
      "installs",
      "install_to_trial_cvr",
      "install_to_subscribe_cvr",
      "install_to_paid_subscription_cvr",
      "cpa_trial",
      "cpa_subscriber"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "metricsFilters": [{ "id": "installs", "values": [500, 100000000] }],
    "sort": [{ "name": "install_to_paid_subscription_cvr", "value": "DESC" }],
    "probabilisticAttribution": true
  }
}
```

If trial rate is high but paid rate is low → problem is trial-to-paid conversion.
If trial rate is already low → problem is in install-to-trial funnel.

---

## "Renewal cohort health — how many subscribers stay past 3rd payment?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["media_source"],
    "metrics": [
      "paid_to_1_renewal_cvr",
      "paid_to_2_renewal_cvr",
      "paid_to_3_renewal_cvr",
      "paid_to_5_renewal_cvr",
      "paid_to_10_renewal_cvr"
    ],
    "dateRange": ["2025-01-01", "2025-04-30"],
    "metricsFilters": [{ "id": "installs", "values": [500, 100000000] }],
    "sort": [{ "name": "paid_to_3_renewal_cvr", "value": "DESC" }],
    "probabilisticAttribution": true
  }
}
```

Use cohorts that are 90+ days old for reliable renewal data.

---

## "Billing retry health"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["media_source"],
    "metrics": [
      "billing_retry_rate",
      "billing_retry_recovery_rate",
      "ontime_payment_rate",
      "after_trial_billing_retry_rate",
      "after_trial_ontime_payment_rate"
    ],
    "dateRange": ["2025-01-01", "2025-05-31"],
    "metricsFilters": [{ "id": "installs", "values": [500, 100000000] }],
    "sort": [{ "name": "billing_retry_rate", "value": "DESC" }],
    "probabilisticAttribution": true
  }
}
```

Healthy benchmarks: `billing_retry_rate` < 10%, `billing_retry_recovery_rate` > 60%, `ontime_payment_rate` > 90%.

---

## "ASA keyword performance"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["keyword_name", "keyword_match_type"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "cpi",
      "subscribers_all",
      "install_to_subscribe_cvr",
      "p_ltv_install"
    ],
    "dateRange": ["2025-01-01", "2025-07-31"],
    "dimensionsFilters": [
      { "id": "media_source", "values": ["Apple Search Ads"] }
    ],
    "metricsFilters": [{ "id": "installs", "values": [20, 100000000] }],
    "sort": [{ "name": "install_to_subscribe_cvr", "value": "DESC" }],
    "pageSize": 50,
    "probabilisticAttribution": true
  }
}
```

---

## "Publisher site quality"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["publisher_site_name", "media_source"],
    "metrics": [
      "installs",
      "spend_base_currency",
      "cpi",
      "rc_payers_d7",
      "install_to_subscribe_cvr",
      "p_ltv_install",
      "rc_refund_rate"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "metricsFilters": [{ "id": "installs", "values": [100, 100000000] }],
    "sort": [{ "name": "p_ltv_install", "value": "DESC" }],
    "pageSize": 50,
    "probabilisticAttribution": true
  }
}
```

Red flags: `rc_payers_d7 / installs < 1%` OR `rc_refund_rate > 15%`.

---

## "Audience segmentation — which age group converts best?"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["user_age", "user_gender", "platform"],
    "metrics": [
      "installs",
      "cpi",
      "install_to_subscribe_cvr",
      "install_to_paid_subscription_cvr",
      "p_ltv_install",
      "p_roi"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "metricsFilters": [{ "id": "installs", "values": [200, 100000000] }],
    "sort": [{ "name": "p_ltv_install", "value": "DESC" }],
    "probabilisticAttribution": true
  }
}
```

---

## "Country tier rollup"

```json
{
  "tool": "query_cohort_view",
  "arguments": {
    "organizationId": "<org-id>",
    "dimensions": ["country_tier", "platform"],
    "metrics": [
      "installs",
      "cpi",
      "p_ltv_install",
      "install_to_subscribe_cvr",
      "p_roi"
    ],
    "dateRange": ["2025-01-01", "2025-06-30"],
    "metricsFilters": [{ "id": "installs", "values": [500, 100000000] }],
    "sort": [{ "name": "p_ltv_install", "value": "DESC" }],
    "probabilisticAttribution": true
  }
}
```

Follow-up: drill into Tier 1 only with `dimensionsFilters: [{ "id": "country_tier", "values": ["tier 1"] }]` and `dimensions: ["country_code"]`.
