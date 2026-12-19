
from langgraph.graph import StateGraph, START, END

from app.agent.state import HelpdeskState
from app.agent.nodes import (
    guardrail_node,
    policy_node,
    employee_node,
)


def route_after_guardrails(state: HelpdeskState) -> str:
    if not state["allowed"]:
        return "end"

    if state["intent"] in ["leave_balance", "employee_information"]:
        return "employee"

    return "policy"


def build_helpdesk_graph():
    workflow = StateGraph(HelpdeskState)

    workflow.add_node("guardrails", guardrail_node)
    workflow.add_node("policy", policy_node)
    workflow.add_node("employee", employee_node)

    workflow.add_edge(START, "guardrails")

    workflow.add_conditional_edges(
        "guardrails",
        route_after_guardrails,
        {
            "policy": "policy",
            "employee": "employee",
            "end": END,
        },
    )

    workflow.add_edge("policy", END)
    workflow.add_edge("employee", END)

    return workflow.compile()


helpdesk_graph = build_helpdesk_graph()


def run_helpdesk_agent(user_input: str) -> dict:
    initial_state = {
        "user_input": user_input,
        "safe_input": "",
        "employee_id": "",
        "allowed": False,
        "guardrail_message": "",
        "answer": "",
        "sources": [],
        "tool_used": "",
        "intent": "",
    }

    result = helpdesk_graph.invoke(initial_state)

    return {
        "question": result.get("safe_input", ""),
        "answer": result["answer"],
        "sources": result.get("sources", []),
        "tool_used": result.get("tool_used", ""),
        "allowed": result["allowed"],
    }
