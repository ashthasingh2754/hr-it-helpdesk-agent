
from app.guardrails.guardrail_manager import apply_guardrails
from app.rag.answer_generator import generate_policy_answer
from app.agent.intent_router import detect_employee_intent
from app.mcp_server.client import (
    get_my_leave_balance,
    get_my_employee_information,
)


def guardrail_node(state: dict) -> dict:
    """Validate user input before processing."""
    result = apply_guardrails(state["user_input"])

    if not result["allowed"]:
        return {
            "allowed": False,
            "guardrail_message": result["message"],
            "answer": result["message"],
            "safe_input": "",
            "sources": [],
            "tool_used": "guardrails",
            "intent": "blocked",
        }

    intent = detect_employee_intent(result["safe_input"])

    return {
        "allowed": True,
        "guardrail_message": result["message"],
        "safe_input": result["safe_input"],
        "intent": intent,
    }


def policy_node(state: dict) -> dict:
    """Answer HR/IT policy questions using RAG."""
    result = generate_policy_answer(state["safe_input"])

    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "tool_used": "rag",
    }


def employee_node(state: dict) -> dict:
    """Retrieve authenticated employee information through MCP."""
    intent = state["intent"]

    if intent == "leave_balance":
        result = get_my_leave_balance()

    elif intent == "employee_information":
        result = get_my_employee_information()

    else:
        return {
            "answer": "I could not determine the employee information requested.",
            "sources": [],
            "tool_used": "mcp",
        }

    if not result.get("success"):
        return {
            "answer": "I could not retrieve your employee information. Please contact HR.",
            "sources": [],
            "tool_used": "mcp",
        }

    data = result["data"]

    if intent == "leave_balance":
        answer = (
            f"Your remaining leave balance is:\n"
            f"- Annual leave: {data['annual_leave_remaining']} days\n"
            f"- Sick leave: {data['sick_leave_remaining']} days\n"
            f"- Casual leave: {data['casual_leave_remaining']} days"
        )
    else:
        answer = (
            f"Your employee information:\n"
            f"- Employee ID: {data['employee_id']}\n"
            f"- Name: {data['full_name']}\n"
            f"- Department: {data['department']}\n"
            f"- Email: {data['email']}"
        )

    return {
        "answer": answer,
        "sources": ["PostgreSQL employee database via MCP"],
        "tool_used": "mcp",
    }
