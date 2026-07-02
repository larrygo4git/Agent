from __future__ import annotations

from datetime import datetime
from pathlib import Path

from causal_observability.anomaly import Anomaly, DailyMetric
from causal_observability.causal import CausalEstimate
from causal_observability.rca import SegmentImpact


def _pct(value: float) -> str:
    return f"{value:.2%}"


def build_markdown_report(
    daily: list[DailyMetric],
    anomaly: Anomaly,
    impacts: list[SegmentImpact],
    estimate: CausalEstimate,
) -> str:
    top_impacts = impacts[:8]
    top = top_impacts[0]

    rows = "\n".join(
        "| {dimension} | {value} | {base} | {incident} | {delta} | {lost:.1f} | {share:.1%} |".format(
            dimension=item.dimension,
            value=item.value,
            base=_pct(item.baseline_rate),
            incident=_pct(item.incident_rate),
            delta=_pct(item.rate_delta),
            lost=item.estimated_lost_conversions,
            share=item.impact_share,
        )
        for item in top_impacts
    )

    trend_rows = "\n".join(
        f"| {item.ds.isoformat()} | {_pct(item.conversion_rate)} | {item.users} | {item.conversions} |"
        for item in daily[-10:]
    )

    return f"""# Causal Observability Incident Report

Generated at: {datetime.utcnow().isoformat(timespec="seconds")}Z

## Executive Summary

The system detected a statistically meaningful drop in `conversion_rate` on `{anomaly.ds.isoformat()}`.
Observed conversion rate was **{_pct(anomaly.observed)}**, compared with an expected baseline of **{_pct(anomaly.expected)}**.
The gap was **{_pct(anomaly.delta)}** with a z-score of **{anomaly.z_score:.2f}**.

The strongest RCA candidate is **{top.dimension}={top.value}**, explaining roughly **{top.impact_share:.1%}** of estimated lost conversions in the single-day incident view.

The causal engine tested the hypothesis **{estimate.treatment}** with **{estimate.method}** and estimated a treatment effect of **{_pct(estimate.effect)}** conversion-rate points, or **{_pct(estimate.relative_effect)}** relative to the treated group's pre-period baseline.

## Metric Timeline

| Date | Conversion Rate | Users | Conversions |
| --- | ---: | ---: | ---: |
{trend_rows}

## RCA Segment Ranking

| Dimension | Segment | Baseline CR | Incident CR | Delta | Est. Lost Conversions | Impact Share |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
{rows}

## Causal Inference Result

| Field | Value |
| --- | ---: |
| Method | {estimate.method} |
| Treatment | {estimate.treatment} |
| Treated pre-period CR | {_pct(estimate.pre_treated_rate)} |
| Treated post-period CR | {_pct(estimate.post_treated_rate)} |
| Control pre-period CR | {_pct(estimate.pre_control_rate)} |
| Control post-period CR | {_pct(estimate.post_control_rate)} |
| Estimated effect | {_pct(estimate.effect)} |
| 95% CI | {_pct(estimate.ci_low)} to {_pct(estimate.ci_high)} |

## Assumption Check

{estimate.assumption_check}

## Recommended Actions

1. Roll back or patch app version `2.0` for iOS users.
2. Compare checkout latency and payment error logs between iOS `1.9` and `2.0`.
3. Add an alert on conversion-rate divergence by `device x app_version`.
4. After mitigation, rerun the causal estimate to measure recovery.
"""


def write_report(markdown: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markdown, encoding="utf-8")
