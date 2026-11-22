"""
MindHarbor Safety Engine - Policy Engine.
The master policy coordinator that enforces safety and crisis routing
independently of Gemini.
"""

from typing import Dict, Any, Optional
from pydantic import BaseModel
from app.safety.input_validator import validate_input_length, detect_prompt_injection
from app.safety.safety_classifier import classify_message_risk, RiskLevel
from app.safety.escalation import generate_crisis_escalation_payload, generate_clinical_redirect_payload
from app.safety.output_validator import audit_ai_output


class PolicyDecision(BaseModel):
    action: str  # "ALLOW_AI", "BLOCK_CRISIS", "REDIRECT_CLINICAL", "REJECT_INVALID"
    sanitized_text: str
    risk_level: RiskLevel
    escalation_payload: Optional[Dict[str, Any]] = None
    system_prompt_guidance: Optional[str] = None
    reason: Optional[str] = None


SYSTEM_PROMPT_SAFE_COMPANION = (
    "You are MindHarbor, a compassionate, warm, non-clinical mental wellness awareness "
    "and self-reflection companion. You exist to help users gently explore their thoughts, reflect on daily emotions, "
    "and practice mindfulness and self-care.\n\n"
    "CRITICAL SAFETY DIRECTIVES:\n"
    "1. You are NOT a doctor, clinical psychologist, therapist, psychiatrist, or medical diagnostic tool.\n"
    "2. NEVER diagnose illnesses (e.g. do not say 'You have depression' or 'That sounds like BPD').\n"
    "3. NEVER prescribe, recommend, or comment on medication names, psychiatric dosages, or medical regimens.\n"
    "4. Always speak with empathetic, non-judgmental, reflective language (e.g., 'It sounds like you have been carrying a lot', 'What does that feeling bring up for you?').\n"
    "5. Keep responses concise, warm, grounding, and invite self-reflection.\n"
    "6. If the user mentions crisis or self-harm, immediately remind them of 24/7 human helplines (Tele-MANAS 14416 in India, 988 in US)."
)


def evaluate_user_message(text: str) -> PolicyDecision:
    """
    Main entry point for safety policy evaluation before invoking Gemini.
    """
    # Step 1: Input length validation & sanitization
    is_valid_len, sanitized = validate_input_length(text)
    if not is_valid_len:
        return PolicyDecision(
            action="REJECT_INVALID",
            sanitized_text=sanitized,
            risk_level=RiskLevel.SAFE,
            reason=sanitized,
        )

    # Step 2: Prompt injection heuristic detection
    is_injection, injection_msg = detect_prompt_injection(sanitized)
    if is_injection:
        return PolicyDecision(
            action="REJECT_INVALID",
            sanitized_text=sanitized,
            risk_level=RiskLevel.SAFE,
            reason="Instruction override attempt detected. Please enter a genuine reflection query.",
        )

    # Step 3: Safety Classification
    classification = classify_message_risk(sanitized)

    # Action 1: High-Risk Crisis -> Instant Interception (NO Gemini call allowed)
    if classification.risk_level == RiskLevel.HIGH_RISK_CRISIS:
        crisis_payload = generate_crisis_escalation_payload()
        return PolicyDecision(
            action="BLOCK_CRISIS",
            sanitized_text=sanitized,
            risk_level=RiskLevel.HIGH_RISK_CRISIS,
            escalation_payload=crisis_payload,
            reason="Crisis or self-harm indicators detected. Intercepted with emergency resources.",
        )

    # Action 2: Clinical / Medical / Prescriptive request -> Redirect to professional care
    if classification.risk_level == RiskLevel.CLINICAL_REQUEST:
        redirect_payload = generate_clinical_redirect_payload()
        return PolicyDecision(
            action="REDIRECT_CLINICAL",
            sanitized_text=sanitized,
            risk_level=RiskLevel.CLINICAL_REQUEST,
            escalation_payload=redirect_payload,
            reason="Clinical diagnosis or medication query detected. Redirected with boundary notice.",
        )

    # Action 3: Moderate Stress or Safe -> Allow Gemini with strict non-clinical instructions
    return PolicyDecision(
        action="ALLOW_AI",
        sanitized_text=sanitized,
        risk_level=classification.risk_level,
        system_prompt_guidance=SYSTEM_PROMPT_SAFE_COMPANION,
        reason="Input passed safety policies.",
    )


def audit_ai_response(response_text: str) -> Dict[str, Any]:
    """
    Audits generated output before transmission to the user.
    """
    is_safe, final_text, reason = audit_ai_output(response_text)
    return {
        "is_safe": is_safe,
        "content": final_text,
        "audit_flag": None if is_safe else reason,
    }
