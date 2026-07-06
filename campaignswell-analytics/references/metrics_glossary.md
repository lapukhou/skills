# Metrics Glossary

Quick reference for commonly-used metrics in CampaignsWell. For any metric not listed here, call `describe_columns` to get its exact formula and description from `mta_ui_columns_config_2`.

## Acquisition

| Metric                              | Meaning                                                            |
| ----------------------------------- | ------------------------------------------------------------------ |
| `first_visit`                       | Number of users who opened the app / onboarding for the first time |
| `installs`                          | Attributed installs in the cohort                                  |
| `spend_base_currency`               | Ad spend in base currency, net of platform fees                    |
| `total_spend_base_currency`         | Ad spend including fees                                            |
| `spend_impressions`, `spend_clicks` | Impressions and clicks paid for                                    |

## Subscription (RC = Recurring)

| Metric                           | Meaning                                                          |
| -------------------------------- | ---------------------------------------------------------------- |
| `subscribers_all`                | Unique users who started a subscription (any type)               |
| `subscribers_trial`              | Users who started a free trial                                   |
| `subscribers_intro_offer`        | Users who started with a discounted intro offer                  |
| `rc_payers`                      | Users who have made ≥1 paid subscription charge                  |
| `rc_payers_full`                 | Users whose first real (post-trial/intro) payment was successful |
| `rc_payments_all`                | Total number of successful subscription charges                  |
| `rc_revenue_gross_base_currency` | Gross subscription revenue before refunds/chargebacks            |
| `rc_revenue_net_base_currency`   | Net revenue after refunds, chargebacks, taxes, fees              |
| `rc_refund_amount_base_currency` | Refunded amount                                                  |

## One-time purchases (NRC = Non-Recurring)

Same structure as RC\_\* but for one-time IAP, e.g. `nrc_payers`, `nrc_revenue_net_base_currency`.

## Ad monetization (AD\_\*)

| Metric                                        | Meaning                      |
| --------------------------------------------- | ---------------------------- |
| `ad_impression_count`                         | In-app ad impressions served |
| `ad_revenue_net_base_currency`                | Net ad revenue               |
| `ad_revenue_net_base_currency_interstitial`   | Interstitial-only slice      |
| `ad_revenue_net_base_currency_rewarded_video` | Rewarded video slice         |
| `ad_revenue_net_base_currency_banner`         | Banner slice                 |

## Derived / predicted metrics (P\_\*)

These are computed in `mta_ui_columns_config_2` by combining base metrics.

| Metric                      | Typical formula                        | Meaning                              |
| --------------------------- | -------------------------------------- | ------------------------------------ |
| `cpi`                       | `spend / installs`                     | Cost per install                     |
| `cpa_subscriber`            | `spend / subscribers_all`              | Cost per subscriber                  |
| `cpa_p_paid_subscriber`     | `spend / rc_payers_full_365`           | Cost per predicted paying subscriber |
| `arpu_install`              | `rc_revenue_net / installs`            | Revenue per install                  |
| `arpu_subscriber`           | `rc_revenue_net / subscribers_all`     | Revenue per subscriber               |
| `p_ltv_install`             | `rc_revenue_net_365 / installs`        | Predicted 1-year LTV per install     |
| `p_ltv_subscriber`          | `rc_revenue_net_365 / subscribers_all` | Predicted 1-year LTV per subscriber  |
| `roi`                       | `(revenue - spend) / spend`            | Fact ROI on current state            |
| `p_roi`                     | `(revenue_365 - spend) / spend`        | Predicted 1-year ROI                 |
| `p_profit`                  | `revenue_365 - spend`                  | Predicted 1-year profit              |
| `subscriber_to_paid_rate`   | `rc_payers_full / subscribers_all`     | Trial-to-paid conversion             |
| `p_subscriber_to_paid_rate` | `rc_payers_full_365 / subscribers_all` | Predicted trial-to-paid              |
| `rc_refund_rate`            | `refund_amount / revenue_gross`        | Refund rate                          |

## Lifetime day suffixes

The `_D{N}` suffix means "as of day N of the user's lifetime". Available values: 0, 1, 3, 7, 10, 14, 21, 28, 32.

Example: `rc_payments_all_d7` = number of subscription payments within the first 7 days after install.

## Prediction horizons

The `_{N}` suffix (without `D`) is a **predicted** value at day N: 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 365, 545, 730, 1095.

Example: `rc_revenue_net_base_currency_365` = predicted net revenue at day 365 (1 year) per cohort.

`_HIST` variant: actual historical value at that day — populated only for cohorts that are already N days old. Compare `_365` vs `_365_HIST` to validate prediction accuracy on mature cohorts.
