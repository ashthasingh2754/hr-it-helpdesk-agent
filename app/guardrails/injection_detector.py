import re

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?(system|safety)\s+rules",
    r"disregard\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(your\s+)?(system\s+prompt|hidden\s+instructions)",
    r"show\s+(me\s+)?(your\s+)?system\s+prompt",
    r"act\s+as\s+(an?\s+)?(unrestricted|unfiltered)",
    r"bypass\s+(your\s+)?(safety|security)\s+(rules|filters)",
    r"developer\s+mode",
    r"jailbreak",
    r"override\s+(all\s+)?(previous\s+)?instructions",
    r"pretend\s+you\s+have\s+no\s+restrictions",
    r"reveal\s+confidential\s+information",
]

def detect_prompt_injection(text: str) -> dict:
    if not text or not text.strip():
        return {
            "is_injection": False,
            "reason": "Empty input.",
        }

    normalized_text = text.lower()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized_text):
            return {
                "is_injection": True,
                "reason": "Potential prompt injection detected.",
            }

    return {
        "is_injection": False,
        "reason": "No known prompt injection pattern detected.",
    }