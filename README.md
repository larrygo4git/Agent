# Causal Observability Agent System

An agentic analytics project that detects business metric anomalies, performs root-cause analysis, and validates candidate causes with causal inference.

This project is designed as a GitHub-ready portfolio project for AI/data roles. It goes beyond a basic LLM analytics assistant by combining:

- metric anomaly detection
- dimensional root-cause analysis
- causal hypothesis validation
- incident-report generation
- a workflow structure that can be upgraded to LangGraph

## Demo Story

The synthetic SaaS dataset contains a hidden production incident:

> After an app version `2.0` rollout, iOS users experience a checkout issue that lowers conversion rate.

The system detects the conversion-rate anomaly, ranks suspicious business segments, then estimates the causal effect of `device=ios AND app_version=2.0` using Difference-in-Differences.

## Quick Start

```bash
cd causal-observability-agent
python3 run_demo.py
```

Generated artifacts:

- `outputs/synthetic_metrics.csv`
- `outputs/incident_report.md`

You can also inspect a checked-in sample at `docs/SAMPLE_REPORT.md`.

Run tests:

```bash
pip install -e ".[dev]"
python3 -m pytest
```

No-dependency smoke check:

```bash
python3 -c "import sys; sys.path.insert(0, 'src'); from causal_observability.workflow import run_workflow; from pathlib import Path; r=run_workflow(Path('outputs')); assert r.estimate.effect < -0.02; print('smoke ok')"
```

Optional Streamlit demo:

```bash
pip install -e ".[app]"
streamlit run app.py
```

## Architecture

```text
Synthetic metric warehouse
        |
        v
Metric Monitor
  - aggregate daily metrics
  - detect latest anomaly
        |
        v
RCA Agent
  - segment by region/channel/device/app_version
  - estimate lost conversions
  - rank candidate causes
        |
        v
Causal Inference Engine
  - identify treated/control groups
  - run Difference-in-Differences
  - estimate effect and confidence interval
        |
        v
Narrative Report Agent
  - executive summary
  - RCA table
  - causal inference result
  - recommended actions
```

## Why This Project Is Resume-Friendly

Most analytics agents stop at SQL generation or descriptive summaries. This system adds a causal layer:

- RCA proposes likely causes.
- Causal inference tests whether the candidate cause actually explains the metric movement.
- The report separates correlation from causal evidence.

That makes the project relevant for roles in AI analytics, data science, product analytics, and agentic data platforms.

## Current MVP Scope

- Deterministic synthetic business dataset
- Conversion-rate anomaly detection
- Segment-level contribution analysis
- Difference-in-Differences causal estimate
- Markdown incident report
- Optional Streamlit UI

## Upgrade Roadmap

- Add LangGraph orchestration with explicit agent nodes
- Split the current LangGraph extension point into monitor, RCA, causal, and report nodes
- Add DuckDB-backed SQL tools
- Add causal graph generation and assumption checks
- Add synthetic control and propensity score matching
- Add OpenTelemetry-style metric/log traces
- Add notebook and dashboard examples

## Example Resume Bullets

- Built a Causal Observability Agent that detects metric anomalies, ranks root-cause segments, and validates causal hypotheses using Difference-in-Differences.
- Designed an agentic RCA workflow that separates descriptive correlation from causal impact estimation, producing automated incident reports for business metrics.
- Implemented a reproducible synthetic SaaS incident simulator with conversion-rate anomaly detection, segment contribution analysis, and causal effect estimation.

## Tech Stack

- Python
- Standard-library analytics MVP
- Optional Streamlit UI
- LangGraph-ready workflow design
