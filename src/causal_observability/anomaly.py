from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from statistics import mean, pstdev

from causal_observability.data import MetricRow


@dataclass(frozen=True)
class DailyMetric:
    ds: date
    users: int
    conversions: int
    conversion_rate: float


@dataclass(frozen=True)
class Anomaly:
    ds: date
    metric: str
    observed: float
    expected: float
    delta: float
    z_score: float


def aggregate_daily(rows: list[MetricRow]) -> list[DailyMetric]:
    buckets: dict[date, list[MetricRow]] = defaultdict(list)
    for row in rows:
        buckets[row.ds].append(row)

    daily: list[DailyMetric] = []
    for ds, group in sorted(buckets.items()):
        users = sum(row.users for row in group)
        conversions = sum(row.conversions for row in group)
        daily.append(DailyMetric(ds, users, conversions, conversions / users))
    return daily


def detect_latest_anomaly(daily: list[DailyMetric], lookback: int = 21) -> Anomaly:
    if len(daily) <= lookback:
        raise ValueError("Need more daily observations than the lookback window.")

    candidates: list[Anomaly] = []
    for idx in range(lookback, len(daily)):
        target = daily[idx]
        baseline = daily[idx - lookback : idx]
        values = [item.conversion_rate for item in baseline]
        expected = mean(values)
        sigma = pstdev(values) or 0.000001
        z_score = (target.conversion_rate - expected) / sigma
        candidates.append(
            Anomaly(
                ds=target.ds,
                metric="conversion_rate",
                observed=target.conversion_rate,
                expected=expected,
                delta=target.conversion_rate - expected,
                z_score=z_score,
            )
        )

    return min(candidates, key=lambda item: item.z_score)
