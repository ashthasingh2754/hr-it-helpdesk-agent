
import re


# Topics supported by the HR-IT Helpdesk Agent
ALLOWED_KEYWORDS = {
    "hr": [
        "leave", "vacation", "annual leave", "sick leave",
        "casual leave", "attendance", "salary", "payroll",
        "employee", "employment", "hr", "human resources",
        "holiday", "policy", "benefits", "work hours",
        "working hours", "joining", "resignation",
        "performance", "appraisal", "manager",
    ],
    "it": [
        "password", "login", "account", "computer",
        "laptop", "software", "hardware", "vpn",
        "wifi", "internet", "email", "phishing",
        "security", "access", "installation",
        "technical", "system", "network", "printer",
        "ticket", "helpdesk", "troubleshoot",
    ],
}

# Common greetings that should be allowed
GREETING_PATTERNS = [
    r"^hi[!. ]*$",
    r"^hello[!. ]*$",
    r"^hey[!. ]*$",
    r"^good morning[!. ]*$",
    r"^good afternoon[!. ]*$",
    r"^good evening[!. ]*$",
    r"^thanks[!. ]*$",
    r"^thank you[!. ]*$",
]


def is_hr_it_question(question: str) -> bool:
    """Check whether a question belongs to HR or IT support."""

    if not question or not question.strip():
        return False

    normalized_question = question.lower().strip()

    # Allow common greetings
    for pattern in GREETING_PATTERNS:
        if re.fullmatch(pattern, normalized_question):
            return True

    # Check for supported HR/IT keywords
    for category_keywords in ALLOWED_KEYWORDS.values():
        for keyword in category_keywords:
            if keyword in normalized_question:
                return True

    return False


def check_topic(question: str) -> dict:
    """Return a topic classification result."""

    if is_hr_it_question(question):
        return {
            "allowed": True,
            "message": "This question is within HR/IT support scope.",
        }

    return {
        "allowed": False,
        "message": (
            "I can only assist with HR and IT-related questions. "
            "Please ask me something about workplace policies, "
            "employee support, or technical assistance."
        ),
    }
