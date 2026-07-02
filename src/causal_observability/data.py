from __future__ import annotations

import csv
import math
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass(frozen=True)
class MetricRow:
    ds: date
    region: str
    channel: str
    device: str
    app_version: str
    users: int
    conversions: int
    revenue: float
    treatment: int
    post_period: int

    @property
    def conversion_rate(self) -> float:
        return self.conversions / self.users if self.users else 0.0


REGIONS = ("NA", "EU", "APAC")
CHANNELS = ("organic", "paid_search", "email")
DEVICES = ("ios", "android", "web")
VERSIONS = ("1.9", "2.0")


def generate_saas_metric_data(days: int = 60, seed: int = 42) -> list[MetricRow]:
    """Generate deterministic demo data with a real injected causal incident.

    The incident: version 2.0 on iOS has a checkout issue after day 45. This
    creates a conversion-rate drop concentrated in a narrow segment.
    """
    rng = random.Random(seed)
    start = date(2026, 4, 1)
    incident_day = 45
    rows: list[MetricRow] = []

    for day_idx in range(days):
        ds = start + timedelta(days=day_idx)
        weekly = 0.012 * math.sin((2 * math.pi * day_idx) / 7)
        trend = 0.00025 * day_idx
        post_period = int(day_idx >= incident_day)

        for region in REGIONS:
            for channel in CHANNELS:
                for device in DEVICES:
                    for version in VERSIONS:
                        base_users = 420
                        if region == "NA":
                            base_users += 80
                        if channel == "paid_search":
                            base_users += 70
                        if device == "ios":
                            base_users += 60
                        if version == "2.0":
                            base_users += 30
                        if device == "ios" and version == "2.0":
                            base_users += 360

                        users = max(50, int(rng.gauss(base_users, 35)))
                        rate = 0.112 + weekly + trend
                        rate += {"organic": 0.008, "paid_search": -0.006, "email": 0.014}[channel]
                        rate += {"ios": 0.006, "android": -0.003, "web": 0.0}[device]
                        rate += {"NA": 0.006, "EU": 0.0, "APAC": -0.005}[region]
                        rate += {"1.9": 0.002, "2.0": 0.0}[version]

                        treatment = int(device == "ios" and version == "2.0")
                        if treatment and post_period:
                            rate -= 0.082

                        rate = min(max(rate, 0.015), 0.35)
                        conversions = sum(1 for _ in range(users) if rng.random() < rate)
                        revenue = round(conversions * rng.uniform(82, 119), 2)

                        rows.append(
                            MetricRow(
                                ds=ds,
                                region=region,
                                channel=channel,
                                device=device,
                                app_version=version,
                                users=users,
                                conversions=conversions,
                                revenue=revenue,
                                treatment=treatment,
                                post_period=post_period,
                            )
                        )
    return rows


def write_csv(rows: list[MetricRow], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "ds",
                "region",
                "channel",
                "device",
                "app_version",
                "users",
                "conversions",
                "revenue",
                "conversion_rate",
                "treatment",
                "post_period",
            ],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "ds": row.ds.isoformat(),
                    "region": row.region,
                    "channel": row.channel,
                    "device": row.device,
                    "app_version": row.app_version,
                    "users": row.users,
                    "conversions": row.conversions,
                    "revenue": f"{row.revenue:.2f}",
                    "conversion_rate": f"{row.conversion_rate:.6f}",
                    "treatment": row.treatment,
                    "post_period": row.post_period,
                }
            )
