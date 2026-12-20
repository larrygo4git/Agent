from pathlib import Path

from causal_observability.workflow import run_workflow


def test_workflow_detects_injected_ios_version_incident(tmp_path: Path) -> None:
    result = run_workflow(tmp_path)

    assert result.anomaly.delta < 0
    assert result.impacts[0].estimated_lost_conversions > 0
    assert result.estimate.effect < -0.02
    assert result.report_path.exists()
    assert result.data_path.exists()

    assert any(
        impact.dimension == "device_app_version"
        and impact.value == "ios_2.0"
        and impact.estimated_lost_conversions > 0
        for impact in result.impacts
    ), "Expected RCA to surface the iOS 2.0 cohort"