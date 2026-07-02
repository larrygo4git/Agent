from __future__ import annotations

from typing import TypedDict


class AgentState(TypedDict, total=False):
    output_dir: str
    anomaly: object
    impacts: object
    estimate: object
    report_path: str


def build_graph():
    """Build a LangGraph version of the workflow when LangGraph is installed.

    The production version would split monitor, RCA, causal inference, and
    report generation into separate nodes. The MVP keeps the runnable path in
    `workflow.py` and exposes this file as the extension point.
    """
    try:
        from langgraph.graph import END, StateGraph
    except ImportError as exc:
        raise ImportError(
            "Install the optional dependency with: pip install -e '.[langgraph]'"
        ) from exc

    from pathlib import Path

    from causal_observability.workflow import run_workflow

    def run_all(state: AgentState) -> AgentState:
        result = run_workflow(Path(state.get("output_dir", "outputs")))
        return {
            "output_dir": str(Path(state.get("output_dir", "outputs"))),
            "anomaly": result.anomaly,
            "impacts": result.impacts,
            "estimate": result.estimate,
            "report_path": str(result.report_path),
        }

    graph = StateGraph(AgentState)
    graph.add_node("causal_observability_workflow", run_all)
    graph.set_entry_point("causal_observability_workflow")
    graph.add_edge("causal_observability_workflow", END)
    return graph.compile()
