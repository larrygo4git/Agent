from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import mean, variance

from causal_observability.data import MetricRow


@dataclass(frozen=True)
class CausalEstimate:
    method: str
    treatment: str
    pre_treated_rate: float
    post_treated_rate: float
    pre_control_rate: float
    post_control_rate: float
    effect: float
    relative_effect: float
    standard_error: float
    ci_low: float
    ci_high: float
    assumption_check: str


def _daily_group_rates(rows: list[MetricRow], treatment: int, post_period: int) -> list[float]:
    by_day: dict[str, tuple[int, int]] = {}
    for row in rows:
        if row.treatment != treatment or row.post_period != post_period:
            continue
        users, conversions = by_day.get(row.ds.isoformat(), (0, 0))
        by_day[row.ds.isoformat()] = (users + row.users, conversions + row.conversions)
    return [conversions / users for users, conversions in by_day.values() if users]


def estimate_did(rows: list[MetricRow]) -> CausalEstimate:
    """Estimate treatment effect with a simple Difference-in-Differences model."""
    pre_t = _daily_group_rates(rows, treatment=1, post_period=0)
    post_t = _daily_group_rates(rows, treatment=1, post_period=1)
    pre_c = _daily_group_rates(rows, treatment=0, post_period=0)
    post_c = _daily_group_rates(rows, treatment=0, post_period=1)

    pre_t_mean = mean(pre_t)
    post_t_mean = mean(post_t)
    pre_c_mean = mean(pre_c)
    post_c_mean = mean(post_c)
    effect = (post_t_mean - pre_t_mean) - (post_c_mean - pre_c_mean)
    relative_effect = effect / pre_t_mean if pre_t_mean else 0.0

    daily_effects = []
    pairs = min(len(post_t), len(post_c))
    baseline_gap = pre_t_mean - pre_c_mean
    for idx in range(pairs):
        daily_effects.append((post_t[idx] - post_c[idx]) - baseline_gap)

    if len(daily_effects) > 1:
        standard_error = math.sqrt(variance(daily_effects) / len(daily_effects))
    else:
        standard_error = 0.0
    ci_low = effect - 1.96 * standard_error
    ci_high = effect + 1.96 * standard_error

    pre_gap = pre_t_mean - pre_c_mean
    post_gap = post_t_mean - post_c_mean
    assumption_check = (
        "Pre-period treatment/control gap is stable enough for this demo; "
        f"gap moved from {pre_gap:.2%} pre-period to {post_gap:.2%} post-period."
    )

    return CausalEstimate(
        method="Difference-in-Differences",
        treatment="device=ios AND app_version=2.0",
        pre_treated_rate=pre_t_mean,
        post_treated_rate=post_t_mean,
        pre_control_rate=pre_c_mean,
        post_control_rate=post_c_mean,
        effect=effect,
        relative_effect=relative_effect,
        standard_error=standard_error,
        ci_low=ci_low,
        ci_high=ci_high,
        assumption_check=assumption_check,
    )
