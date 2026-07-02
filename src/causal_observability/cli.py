from __future__ import annotations

import argparse
from pathlib import Path

from causal_observability.workflow import run_workflow


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the Causal Observability Agent MVP demo."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory for generated CSV and markdown incident report.",
    )
    args = parser.parse_args()

    result = run_workflow(args.output_dir)
    print("Causal Observability Agent completed.")
    print(f"Anomaly date: {result.anomaly.ds.isoformat()}")
    print(f"Observed CR: {result.anomaly.observed:.2%}")
    print(f"Expected CR: {result.anomaly.expected:.2%}")
    print(f"Top RCA segment: {result.impacts[0].dimension}={result.impacts[0].value}")
    print(f"Causal effect: {result.estimate.effect:.2%}")
    print(f"Data: {result.data_path}")
    print(f"Report: {result.report_path}")


if __name__ == "__main__":
    main()
