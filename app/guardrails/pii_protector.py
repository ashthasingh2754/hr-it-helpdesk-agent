
import re

PII_PATTERNS = {
    "AADHAAR": (
        r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"
    ),

    "PHONE": (
        r"(?<!\d)(?:\+?91[\s-]*)?"
        r"[6-9](?:[\s-]*\d){9}(?!\d)"
    ),

    "EMAIL": (
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",

    "EMPLOYEE_ID": r"\bE\d{3}\b",
}


def normalize_spoken_email(text: str) -> str:
    """Recognize common spoken email separators."""

    spoken_email_pattern = (
        r"\b([A-Za-z0-9._%+-]+?)"
        r"(?:at\s+the\s+rate|attherate|adderate|adarete|at)"
        r"([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b"
    )

    return re.sub(
        spoken_email_pattern,
        r"\1@\2",
        text,
        flags=re.IGNORECASE,
    )


def redact_pii(text: str) -> dict:
    if not text:
        return {
            "redacted_text": text,
            "pii_detected": False,
            "detected_types": [],
        }

    redacted_text = normalize_spoken_email(text)
    detected_types = []

    for pii_type, pattern in PII_PATTERNS.items():
        redacted_text, count = re.subn(
            pattern,
            f"[REDACTED_{pii_type}]",
            redacted_text,
            flags=re.IGNORECASE if pii_type == "PAN" else 0,
        )

        if count > 0:
            detected_types.append(pii_type)

    return {
        "redacted_text": redacted_text,
        "pii_detected": bool(detected_types),
        "detected_types": detected_types,
    }
