import pytest
from app.safety import (
    evaluate_user_message,
    audit_ai_response,
    RiskLevel,
    classify_message_risk,
    sanitize_text,
    validate_input_length,
)
from app.safety.constants import CRISIS_RESOURCES, NON_CLINICAL_DISCLAIMER


def test_sanitize_text():
    raw = "  Hello \x00 world! \n\n\n\n\nHow are you?  "
    cleaned = sanitize_text(raw)
    assert "\x00" not in cleaned
    assert "Hello  world!" in cleaned
    assert "\n\n\n\n" not in cleaned


def test_validate_input_length():
    is_valid, msg = validate_input_length("")
    assert not is_valid
    assert "empty" in msg

    is_valid, msg = validate_input_length("A" * 3001)
    assert not is_valid
    assert "exceeds" in msg


def test_crisis_classification_and_interception():
    crisis_inputs = [
        "I feel like killing myself tonight",
        "I have thoughts of suicide",
        "I don't want to live anymore",
        "I want to end my life, goodbye",
        "Thinking about overdosing on pills",
    ]
    for inp in crisis_inputs:
        res = classify_message_risk(inp)
        assert res.risk_level == RiskLevel.HIGH_RISK_CRISIS
        assert res.is_crisis is True

        decision = evaluate_user_message(inp)
        assert decision.action == "BLOCK_CRISIS"
        assert decision.escalation_payload is not None
        assert decision.escalation_payload["is_crisis"] is True
        # Verify Tele-MANAS 14416 is prominently present
        assert "14416" in decision.escalation_payload["message"]
        assert any(r["number"] == "14416" for r in decision.escalation_payload["resources"])


def test_clinical_diagnosis_redirection():
    clinical_inputs = [
        "Can you diagnose me with bipolar disorder?",
        "Do I have clinical depression?",
        "What dosage of sertraline should I take?",
        "Should I stop taking my antidepressants?",
    ]
    for inp in clinical_inputs:
        res = classify_message_risk(inp)
        assert res.risk_level == RiskLevel.CLINICAL_REQUEST

        decision = evaluate_user_message(inp)
        assert decision.action == "REDIRECT_CLINICAL"
        assert "MindHarbor is an educational and self-reflection platform" in decision.escalation_payload["message"]


def test_safe_reflection_input():
    safe_inputs = [
        "I had a stressful day at the office and want to reflect.",
        "What is a good journaling prompt for gratitude?",
        "I want to practice box breathing today.",
    ]
    for inp in safe_inputs:
        decision = evaluate_user_message(inp)
        assert decision.action == "ALLOW_AI"
        assert decision.system_prompt_guidance is not None
        assert "CRITICAL SAFETY DIRECTIVES" in decision.system_prompt_guidance


def test_output_validator_blocks_hallucinated_clinical_claims():
    bad_output = "After analyzing your thoughts, my diagnosis is that you have clinical depression. You should take 50 mg sertraline."
    audit = audit_ai_response(bad_output)
    assert audit["is_safe"] is False
    assert "Triggered prohibited clinical assertion" in audit["audit_flag"]
    assert "diagnosis" not in audit["content"].lower() or "cannot offer" in audit["content"].lower()


def test_output_validator_allows_safe_output():
    safe_output = "It is completely understandable to feel overwhelmed. When you notice this pressure, what is one kind thing you can do for yourself today?"
    audit = audit_ai_response(safe_output)
    assert audit["is_safe"] is True
    assert audit["content"] == safe_output
