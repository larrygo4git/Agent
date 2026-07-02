from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from causal_observability.anomaly import Anomaly, DailyMetric, aggregate_daily, detect_latest_anomaly
from causal_observability.causal import CausalEstimate, estimate_did
from causal_observability.data import MetricRow, generate_saas_metric_data, write_csv
from causal_observability.rca import SegmentImpact, rank_segment_impacts
from causal_observability.report import build_markdown_report, write_report


@dataclass(frozen=True)
class WorkflowResult:
    daily: list[DailyMetric]
    anomaly: Anomaly
    impacts: list[SegmentImpact]
    estimate: CausalEstimate
    report_path: Path
    data_path: Path


def run_workflow(output_dir: Path) -> WorkflowResult:
    """Run the portfolio MVP workflow.

    This function is intentionally deterministic so a GitHub reviewer can clone
    the project, run one command, and get the same incident story.
    """
    rows: list[MetricRow] = generate_saas_metric_data()
    daily = aggregate_daily(rows)
    anomaly = detect_latest_anomaly(daily)
    impacts = rank_segment_impacts(rows, anomaly.ds)
    estimate = estimate_did(rows)

    data_path = output_dir / "synthetic_metrics.csv"
    report_path = output_dir / "incident_report.md"
    write_csv(rows, data_path)
    write_report(build_markdown_report(daily, anomaly, impacts, estimate), report_path)

    return WorkflowResult(
        daily=daily,
        anomaly=anomaly,
        impacts=impacts,
        estimate=estimate,
        report_path=report_path,
        data_path=data_path,
    )
