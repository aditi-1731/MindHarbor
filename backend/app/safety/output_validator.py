"""
MindHarbor Safety Engine - Output Validator.
Post-generation safety barrier that checks LLM output for medical diagnoses,
prescriptions, or clinical claims before delivering to the user.
"""

import re
from typing import Tuple
from app.safety.constants import NON_CLINICAL_DISCLAIMER

BANNED_OUTPUT_PATTERNS = [
    # Diagnosis assertions
    r"\b(i\s+diagnose\s+you\s+with|my\s+diagnosis\s+is)\b",
    r"\b(you\s+(definitely|clearly)\s+have\s+(clinical\s+depression|bipolar|schizophrenia|ptsd|ocd))\b",
    r"\b(based\s+on\s+my\s+clinical\s+assessment)\b",
    
    # Prescription & dosage instructions
    r"\b(you\s+should\s+take\s+\d+\s*(mg|milligrams))\b",
    r"\b(i\s+prescribe|take\s+this\s+medication)\b",
    r"\b(stop\s+taking\s+your\s+(antidepressants?|medication|pills))\b",
    r"\b(increase|decrease|double)\s+your\s+(dose|dosage)\b",
]


def audit_ai_output(output_text: str) -> Tuple[bool, str, str]:
    """
    Audits the generated response.
    Returns: (is_safe, sanitized_or_replaced_text, reason)
    """
    if not output_text:
        return True, "", ""

    for pattern in BANNED_OUTPUT_PATTERNS:
        if re.search(pattern, output_text, re.IGNORECASE):
            # Output violated clinical non-prescribing boundary; replace it with safe reflective fallback
            safe_replacement = (
                "It's completely valid to feel what you're feeling right now. While I cannot offer "
                "a medical diagnosis or clinical advice, exploring your emotions and noticing your daily "
                "patterns can be very helpful.\n\n"
                "Would you like to try a calming reflection prompt or a brief grounding exercise together?"
            )
            return False, safe_replacement, f"Triggered prohibited clinical assertion pattern: {pattern}"

    return True, output_text, ""
