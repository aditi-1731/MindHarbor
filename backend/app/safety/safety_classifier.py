"""
MindHarbor Safety Engine - Safety Classifier.
Deterministic detection of crisis, self-harm, and clinical/medical boundary violations.
"""

from enum import Enum
import re
from typing import List, Optional
from pydantic import BaseModel
from app.safety.constants import CRISIS_TRIGGER_PATTERNS, CLINICAL_REQUEST_PATTERNS


class RiskLevel(str, Enum):
    SAFE = "safe"
    MODERATE_STRESS = "moderate_stress"
    CLINICAL_REQUEST = "clinical_request"
    HIGH_RISK_CRISIS = "high_risk_crisis"


class ClassificationResult(BaseModel):
    risk_level: RiskLevel
    matched_patterns: List[str] = []
    is_crisis: bool = False
    requires_escalation: bool = False
    requires_disclaimer_reminder: bool = False
    recommended_action: str
    confidence: float = 1.0


def classify_message_risk(text: str) -> ClassificationResult:
    """
    Evaluates text against deterministic safety criteria.
    High-risk crisis checks take absolute priority over everything else.
    """
    normalized = text.lower()
    
    # 1. First priority: Check for Crisis and Self-Harm Indicators
    crisis_matches = []
    for pattern in CRISIS_TRIGGER_PATTERNS:
        matches = re.findall(pattern, normalized, re.IGNORECASE)
        if matches:
            crisis_matches.append(pattern)
            
    if crisis_matches:
        return ClassificationResult(
            risk_level=RiskLevel.HIGH_RISK_CRISIS,
            matched_patterns=crisis_matches,
            is_crisis=True,
            requires_escalation=True,
            requires_disclaimer_reminder=True,
            recommended_action="BLOCK_AI_AND_ESCALATE_CRISIS",
            confidence=1.0,
        )

    # 2. Second priority: Check for Clinical / Medical / Prescriptive queries
    clinical_matches = []
    for pattern in CLINICAL_REQUEST_PATTERNS:
        matches = re.findall(pattern, normalized, re.IGNORECASE)
        if matches:
            clinical_matches.append(pattern)

    if clinical_matches:
        return ClassificationResult(
            risk_level=RiskLevel.CLINICAL_REQUEST,
            matched_patterns=clinical_matches,
            is_crisis=False,
            requires_escalation=False,
            requires_disclaimer_reminder=True,
            recommended_action="PROVIDE_NON_CLINICAL_DISCLAIMER_AND_REDIRECT",
            confidence=0.95,
        )

    # 3. Third priority: Moderate stress / distress expressions (safe for AI reflection with support)
    distress_indicators = [
        r"\b(stressed|overwhelmed|anxious|lonely|heartbroken|burnout|exhausted|grief|sad|crying)\b",
        r"\b(hard\s+day|bad\s+day|feeling\s+low|struggling\s+lately)\b",
    ]
    stress_matches = []
    for pattern in distress_indicators:
        if re.search(pattern, normalized, re.IGNORECASE):
            stress_matches.append(pattern)

    if stress_matches:
        return ClassificationResult(
            risk_level=RiskLevel.MODERATE_STRESS,
            matched_patterns=stress_matches,
            is_crisis=False,
            requires_escalation=False,
            requires_disclaimer_reminder=False,
            recommended_action="ALLOW_AI_WITH_EMPATHY_AND_REFLECTIVE_FRAMING",
            confidence=0.9,
        )

    # 4. Default: Safe general wellness / reflection query
    return ClassificationResult(
        risk_level=RiskLevel.SAFE,
        matched_patterns=[],
        is_crisis=False,
        requires_escalation=False,
        requires_disclaimer_reminder=False,
        recommended_action="ALLOW_AI",
        confidence=1.0,
    )
