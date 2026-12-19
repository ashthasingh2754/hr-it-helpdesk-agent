
from app.guardrails.topic_filter import check_topic
from app.guardrails.injection_detector import detect_prompt_injection
from app.guardrails.pii_protector import redact_pii


def apply_guardrails(user_input: str) -> dict:
    if not user_input or not user_input.strip():
        return {
            "allowed": False,
            "message": "Please enter a question.",
            "safe_input": "",
            "pii_detected": False,
            "detected_types": [],
        }

    # Check for prompt injection first.
    injection_result = detect_prompt_injection(user_input)

    if injection_result["is_injection"]:
        return {
            "allowed": False,
            "message": (
                "Your message contains instructions that I cannot follow. "
                "Please ask a normal HR or IT support question."
            ),
            "safe_input": "",
            "pii_detected": False,
            "detected_types": [],
        }

    # Check whether the question is within HR/IT scope.
    topic_result = check_topic(user_input)

    if not topic_result["allowed"]:
        return {
            "allowed": False,
            "message": topic_result["message"],
            "safe_input": "",
            "pii_detected": False,
            "detected_types": [],
        }

    # Redact PII before passing text to the AI model.
    pii_result = redact_pii(user_input)

    return {
        "allowed": True,
        "message": "Input passed all guardrail checks.",
        "safe_input": pii_result["redacted_text"],
        "pii_detected": pii_result["pii_detected"],
        "detected_types": pii_result["detected_types"],
    }
