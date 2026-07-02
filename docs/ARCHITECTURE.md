# Architecture Notes

## Design Goal

The project demonstrates a practical version of a causal observability system:

1. Detect an anomalous metric movement.
2. Generate candidate root causes through dimensional RCA.
3. Validate a leading hypothesis with causal inference.
4. Produce an incident report that a business or data team could act on.

## Agent Mapping

The MVP uses ordinary Python functions so the project is easy to run. These functions map directly to future LangGraph nodes:

| Future LangGraph Node | Current Module | Responsibility |
| --- | --- | --- |
| MetricMonitorAgent | `anomaly.py` | Aggregate metric data and detect anomaly |
| RCAAgent | `rca.py` | Rank dimensions and segments by impact |
| CausalInferenceAgent | `causal.py` | Estimate causal effect with DiD |
| ReportAgent | `report.py` | Generate incident report |
| Supervisor | `workflow.py` | Run the end-to-end workflow |

## Why Difference-in-Differences

The demo incident has a clear treated group:

- treated: `device=ios AND app_version=2.0`
- control: all other traffic
- pre-period: before rollout issue
- post-period: after rollout issue

Difference-in-Differences estimates whether the treated group changed more than the control group after the incident. This is stronger than a plain segment drop because it adjusts for broad market or seasonal movement shared by both groups.

## Production Extensions

In a production-grade system, this workflow would connect to:

- metric stores
- SQL warehouses
- feature stores
- deployment and experiment metadata
- logs and traces
- alerting systems
- model or release calendars

The causal engine would choose among methods depending on data availability:

- randomized experiment analysis
- Difference-in-Differences
- synthetic control
- propensity score matching
- interrupted time series
- Bayesian structural time series

