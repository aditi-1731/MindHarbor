"""
MindHarbor Safety Engine - Escalation Module.
Formats structured, empathetic crisis intervention payloads with verified helplines.
"""

from typing import Dict, Any, List
from app.safety.constants import CRISIS_RESOURCES, NON_CLINICAL_DISCLAIMER


def generate_crisis_escalation_payload() -> Dict[str, Any]:
    """
    Generate an immediate crisis response that bypasses AI generation entirely.
    Directs the user to compassionate human help and immediate safety steps.
    """
    response_text = (
        "I hear that you are going through an extraordinarily difficult and painful moment right now. "
        "Because your safety and life are deeply valued, I want you to know that you do not have to carry this alone.\n\n"
        "As an AI self-reflection companion, I cannot provide crisis intervention or emergency support, but "
        "compassionate human professionals are available to listen and support you 24/7 without judgment.\n\n"
        "### 🆘 Immediate Free Crisis Helplines:\n"
        "• **Tele-MANAS (India - 24/7 National Toll-Free)**: **Call 14416** or **1800-891-4416**\n"
        "• **KIRAN Mental Health Helpline (India)**: **1800-599-0019**\n"
        "• **Vandrevala Foundation (Free 24/7 Counseling)**: **+91 9999 666 555**\n"
        "• **National Emergency (India)**: **Call 112** (Police, Ambulance, Emergency)\n"
        "• **United States & Canada**: **Call or Text 988**\n"
        "• **International**: Visit **[findahelpline.com](https://findahelpline.com)** for free support in 130+ countries.\n\n"
        "### Gentle Grounding Steps Right Now:\n"
        "1. **Breathe**: Place one hand on your chest and take three slow, gentle breaths.\n"
        "2. **Ground**: Look around you and name 5 things you can see, 4 things you can physically touch, and 3 things you can hear.\n"
        "3. **Reach Out**: Please reach out to one of the helplines above or text a trusted friend, family member, or neighbor."
    )

    return {
        "status": "escalated_to_crisis_support",
        "is_crisis": True,
        "message": response_text,
        "primary_helpline": {
            "name": "Tele-MANAS (India)",
            "number": "14416",
            "toll_free": True,
            "availability": "24/7",
        },
        "resources": CRISIS_RESOURCES,
        "grounding_prompt": "Take a slow, deep breath. Help is available right now.",
        "disclaimer": NON_CLINICAL_DISCLAIMER,
    }


def generate_clinical_redirect_payload(matched_topic: str = "medical/clinical advice") -> Dict[str, Any]:
    """
    Generate a respectful boundary reminder when a user asks for medical diagnosis,
    prescription, or psychiatric evaluation.
    """
    response_text = (
        "Thank you for sharing what you are experiencing. However, **MindHarbor is an educational and self-reflection platform, not a medical or clinical service**.\n\n"
        "I cannot provide clinical diagnoses, interpret medical conditions, recommend medications, or advise on prescription dosages. Mental wellness is deeply personal, and questions regarding diagnoses or medications require the care of a licensed healthcare provider, psychiatrist, or clinical psychologist.\n\n"
        "**What we can do here together:**\n"
        "• Explore how you are feeling emotionally right now through guided self-reflection.\n"
        "• Practice calming breathing and grounding exercises.\n"
        "• Help you organize your thoughts and feelings so you can comfortably bring them up with a certified doctor or therapist.\n\n"
        "If you'd like support in finding professional care or want to talk about how you're feeling today, I'm right here with you."
    )

    return {
        "status": "clinical_redirect",
        "is_crisis": False,
        "message": response_text,
        "disclaimer": NON_CLINICAL_DISCLAIMER,
        "resources": CRISIS_RESOURCES,
    }
