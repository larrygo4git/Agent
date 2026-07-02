# Sample Incident Report

## Executive Summary

The system detected a statistically meaningful drop in `conversion_rate` on `2026-05-17`.

- Observed conversion rate: **10.11%**
- Expected conversion rate: **12.82%**
- Gap: **-2.71%**
- Z-score: **-2.91**

The strongest RCA candidate is **app_version=2.0**, explaining roughly **91.1%** of estimated lost conversions in the single-day incident view.

The causal engine tested the hypothesis **device=ios AND app_version=2.0** with **Difference-in-Differences** and estimated a treatment effect of **-8.26%** conversion-rate points.

## RCA Segment Ranking

| Dimension | Segment | Baseline CR | Incident CR | Delta | Est. Lost Conversions | Impact Share |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| app_version | 2.0 | 12.73% | 8.36% | -4.37% | 756.5 | 91.1% |
| device | ios | 13.06% | 7.82% | -5.24% | 679.7 | 81.8% |
| device_app_version | ios_2.0 | 12.89% | 4.82% | -8.07% | 669.9 | 80.7% |

## Causal Inference Result

| Field | Value |
| --- | ---: |
| Method | Difference-in-Differences |
| Treatment | device=ios AND app_version=2.0 |
| Treated pre-period CR | 13.01% |
| Treated post-period CR | 5.45% |
| Control pre-period CR | 12.47% |
| Control post-period CR | 13.16% |
| Estimated effect | -8.26% |
| 95% CI | -8.45% to -8.07% |

## Recommended Actions

1. Roll back or patch app version `2.0` for iOS users.
2. Compare checkout latency and payment error logs between iOS `1.9` and `2.0`.
3. Add an alert on conversion-rate divergence by `device x app_version`.
4. After mitigation, rerun the causal estimate to measure recovery.
