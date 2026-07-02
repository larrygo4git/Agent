from __future__ import annotations

from pathlib import Path

import streamlit as st

from causal_observability.workflow import run_workflow


st.set_page_config(page_title="Causal Observability Agent", layout="wide")

st.title("Causal Observability Agent")
st.caption("Metric anomaly RCA + causal inference incident report")

if st.button("Run demo workflow", type="primary"):
    with st.spinner("Analyzing metric anomaly..."):
        st.session_state["result"] = run_workflow(Path("outputs"))

result = st.session_state.get("result")
if result:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Anomaly date", result.anomaly.ds.isoformat())
    col2.metric("Observed CR", f"{result.anomaly.observed:.2%}")
    col3.metric("Expected CR", f"{result.anomaly.expected:.2%}")
    col4.metric("Causal effect", f"{result.estimate.effect:.2%}")

    st.subheader("Top RCA Segments")
    st.dataframe(
        [
            {
                "dimension": item.dimension,
                "segment": item.value,
                "baseline_cr": item.baseline_rate,
                "incident_cr": item.incident_rate,
                "delta": item.rate_delta,
                "lost_conversions": item.estimated_lost_conversions,
                "impact_share": item.impact_share,
            }
            for item in result.impacts[:8]
        ],
        use_container_width=True,
    )

    st.subheader("Causal Estimate")
    st.json(
        {
            "method": result.estimate.method,
            "treatment": result.estimate.treatment,
            "effect": result.estimate.effect,
            "relative_effect": result.estimate.relative_effect,
            "ci_low": result.estimate.ci_low,
            "ci_high": result.estimate.ci_high,
            "assumption_check": result.estimate.assumption_check,
        }
    )

    st.subheader("Incident Report")
    st.markdown(result.report_path.read_text(encoding="utf-8"))
else:
    st.info("Run the demo workflow to generate the incident analysis.")
