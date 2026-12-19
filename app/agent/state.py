
from typing import TypedDict, List


class HelpdeskState(TypedDict):
    user_input: str
    safe_input: str
    employee_id: str
    allowed: bool
    guardrail_message: str
    answer: str
    sources: List[str]
    tool_used: str
    intent: str
