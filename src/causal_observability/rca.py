from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

from causal_observability.data import MetricRow


@dataclass(frozen=True)
class SegmentImpact:
    dimension: str
    value: str
    baseline_rate: float
    incident_rate: float
    rate_delta: float
    incident_users: int
    estimated_lost_conversions: float
    impact_share: float


DIMENSIONS = ("region", "channel", "device", "app_version", "device_app_version")


def _segment_value(row: MetricRow, dimension: str) -> str:
    if dimension == "device_app_version":
        return f"{row.device}_{row.app_version}"
    return str(getattr(row, dimension))


def _rate(rows: list[MetricRow]) -> float:
    users = sum(row.users for row in rows)
    conversions = sum(row.conversions for row in rows)
    return conversions / users if users else 0.0


def rank_segment_impacts(
    rows: list[MetricRow],
    incident_date: date,
    baseline_days: int = 14,
) -> list[SegmentImpact]:
    baseline_start = incident_date - timedelta(days=baseline_days)
    baseline_rows = [row for row in rows if baseline_start <= row.ds < incident_date]
    incident_rows = [row for row in rows if row.ds == incident_date]

    baseline_overall = _rate(baseline_rows)
    incident_overall = _rate(incident_rows)
    total_users = sum(row.users for row in incident_rows)
    total_lost = max(0.0, (baseline_overall - incident_overall) * total_users)

    impacts: list[SegmentImpact] = []
    for dimension in DIMENSIONS:
        baseline_groups: dict[str, list[MetricRow]] = defaultdict(list)
        incident_groups: dict[str, list[MetricRow]] = defaultdict(list)

        for row in baseline_rows:
            baseline_groups[_segment_value(row, dimension)].append(row)
        for row in incident_rows:
            incident_groups[_segment_value(row, dimension)].append(row)

        for value, group in incident_groups.items():
            base_group = baseline_groups.get(value, [])
            if not base_group:
                continue
            baseline_rate = _rate(base_group)
            incident_rate = _rate(group)
            incident_users = sum(row.users for row in group)
            lost = max(0.0, (baseline_rate - incident_rate) * incident_users)
            share = lost / total_lost if total_lost > 0 else 0.0
            impacts.append(
                SegmentImpact(
                    dimension=dimension,
                    value=value,
                    baseline_rate=baseline_rate,
                    incident_rate=incident_rate,
                    rate_delta=incident_rate - baseline_rate,
                    incident_users=incident_users,
                    estimated_lost_conversions=lost,
                    impact_share=share,
                )
            )

    return sorted(impacts, key=lambda item: item.estimated_lost_conversions, reverse=True)
