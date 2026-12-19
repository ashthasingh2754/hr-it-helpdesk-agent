
import re


PERSONAL_INDICATORS = [
    r"\bmy\b",
    r"\bme\b",
    r"\bi\b",
    r"\bmine\b",
    r"\bmyself\b",
]

LEAVE_INDICATORS = [
    "leave balance",
    "leave remaining",
    "remaining leave",
    "annual leave balance",
    "sick leave balance",
    "casual leave balance",
    "leave days do i have",
    "how many leaves do i have",
]

EMPLOYEE_INFO_INDICATORS = [
    "my employee information",
    "my employee details",
    "my profile",
    "my department",
    "my employee id",
    "who am i",
]


def detect_employee_intent(question: str) -> str:
    normalized = question.lower().strip()

    is_personal = any(
        re.search(pattern, normalized)
        for pattern in PERSONAL_INDICATORS
    )

    if not is_personal:
        return "policy"

    if any(term in normalized for term in LEAVE_INDICATORS):
        return "leave_balance"

    if any(term in normalized for term in EMPLOYEE_INFO_INDICATORS):
        return "employee_information"

    return "policy"
