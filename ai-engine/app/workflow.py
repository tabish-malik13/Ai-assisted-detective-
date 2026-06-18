import logging
from langgraph.graph import StateGraph, END
from app.agents.state import InvestigationState
from app.agents.context_search import context_search_agent
from app.agents.root_cause import root_cause_agent
from app.agents.action_dispatcher import action_dispatcher_agent

logger = logging.getLogger("ai-engine")


def build_investigation_graph():
    workflow = StateGraph(InvestigationState)

    workflow.add_node("search_context", context_search_agent)
    workflow.add_node("analyze_root_cause", root_cause_agent)
    workflow.add_node("dispatch_action", action_dispatcher_agent)

    workflow.set_entry_point("search_context")
    workflow.add_edge("search_context", "analyze_root_cause")
    workflow.add_edge("analyze_root_cause", "dispatch_action")
    workflow.add_edge("dispatch_action", END)

    return workflow.compile()


def run_investigation(payload: dict):
    logger.info(f"starting investigation | trace={payload.get('trace_id')}")

    graph = build_investigation_graph()

    initial_state = InvestigationState(
        trace_id=payload.get("trace_id", "N/A"),
        service=payload.get("service", "N/A"),
        message=payload.get("message", "N/A"),
        historic_context="",
        root_cause="",
        remediation_plan=""
    )

    result = graph.invoke(initial_state)

    logger.info(
        f"investigation complete | trace={result['trace_id']} "
        f"root_cause={result['root_cause'][:80]} "
        f"remediation={result['remediation_plan'][:80]}"
    )
    return result
