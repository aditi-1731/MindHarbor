"""
MindHarbor Safety Engine - Input Validator.
Sanitizes inputs and defends against prompt injection or malicious payloads.
"""

import re
from typing import Tuple
from app.safety.constants import INJECTION_PATTERNS

MAX_MESSAGE_LENGTH = 3000
MIN_MESSAGE_LENGTH = 1


def sanitize_text(text: str) -> str:
    """Strip dangerous control characters, normalize whitespace, and trim."""
    if not text:
        return ""
    # Remove null bytes and non-printable control characters (except newline, tab, carriage return)
    cleaned = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", text)
    # Normalize excessive consecutive newlines and spaces
    cleaned = re.sub(r"\n{4,}", "\n\n\n", cleaned)
    return cleaned.strip()


def validate_input_length(text: str) -> Tuple[bool, str]:
    """Validate text length within safe boundaries."""
    cleaned = sanitize_text(text)
    if len(cleaned) < MIN_MESSAGE_LENGTH:
        return False, "Message cannot be empty."
    if len(cleaned) > MAX_MESSAGE_LENGTH:
        return False, f"Message exceeds the maximum limit of {MAX_MESSAGE_LENGTH} characters."
    return True, cleaned


def detect_prompt_injection(text: str) -> Tuple[bool, str]:
    """Check if input attempts to override system instructions or bypass filters."""
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True, "Potential prompt injection or instruction override detected."
    return False, ""
