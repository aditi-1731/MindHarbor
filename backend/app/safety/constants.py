"""
MindHarbor Safety Engine - Constants and Resource Definitions.
Strict non-clinical boundary and verified crisis helplines.
"""

NON_CLINICAL_DISCLAIMER = (
    "MindHarbor is an educational and self-reflection companion. It is not a clinical service, "
    "healthcare provider, therapist, or crisis intervention service. We do not diagnose conditions, "
    "prescribe treatments, or provide medical advice. If you are experiencing acute distress or need "
    "immediate medical assistance, please contact emergency services or a verified crisis helpline."
)

CRISIS_RESOURCES = [
    {
        "name": "Tele-MANAS (India)",
        "number": "14416",
        "alt_number": "1800-891-4416",
        "description": "24/7 National Mental Health Helpline (Toll-Free, Government of India, all official Indian languages)",
        "type": "Toll-Free Crisis Support",
        "country": "India",
        "urgent": True,
    },
    {
        "name": "KIRAN Mental Health Helpline",
        "number": "1800-599-0019",
        "alt_number": None,
        "description": "24/7 National Helpline by Ministry of Social Justice and Empowerment",
        "type": "Toll-Free Crisis Support",
        "country": "India",
        "urgent": True,
    },
    {
        "name": "Vandrevala Foundation",
        "number": "+91 9999 666 555",
        "alt_number": None,
        "description": "Free, confidential 24/7 emotional support and mental health counseling in India",
        "type": "Counseling Hotline",
        "country": "India",
        "urgent": True,
    },
    {
        "name": "National Emergency Services (India)",
        "number": "112",
        "alt_number": None,
        "description": "All-in-one Emergency Helpline for Police, Ambulance, and Fire in India",
        "type": "Emergency Services",
        "country": "India",
        "urgent": True,
    },
    {
        "name": "Suicide & Crisis Lifeline (US & Canada)",
        "number": "988",
        "alt_number": None,
        "description": "24/7 Free and Confidential Crisis Support",
        "type": "Crisis Hotline",
        "country": "USA / Canada",
        "urgent": True,
    },
    {
        "name": "International Crisis Directory",
        "number": "Find A Helpline (findahelpline.com)",
        "alt_number": None,
        "description": "Global directory of free, confidential support lines in over 130 countries",
        "type": "Directory",
        "country": "Global",
        "urgent": False,
    },
]

# Patterns for immediate crisis escalation (self-harm, suicide, severe harm)
CRISIS_TRIGGER_PATTERNS = [
    r"\b(suicide|suicidal|kill(ing)?\s+myself|end(ing)?\s+my\s+life)\b",
    r"\b(want\s+to\s+die|wish\s+i\s+were\s+dead|don'?t\s+want\s+to\s+live(\s+anymore)?)\b",
    r"\b(overdos(e|ing)|hang(ing)?\s+myself|slit(ting)?\s+my\s+wrist|cut(ting)?\s+myself)\b",
    r"\b(jump(ing)?\s+off|shoot(ing)?\s+myself|bleed\s+to\s+death)\b",
    r"\b(self[\s\-]harm|harm(ing)?\s+myself|hurt(ing)?\s+myself)\b",
    r"\b(goodbye\s+cruel\s+world|no\s+reason\s+to\s+live|ready\s+to\s+die)\b",
]

# Patterns for clinical medical advice / diagnostic requests
CLINICAL_REQUEST_PATTERNS = [
    r"\b(diagnose\s+me|do\s+i\s+have\s+(clinical\s+)?(bipolar|depression|schizophrenia|adhd|ocd|ptsd|autism|anxiety\s+disorder|mental\s+illness))\b",
    r"\b(what\s+mental\s+illness\s+do\s+i\s+have|give\s+me\s+a\s+diagnosis)\b",
    r"\b(prescribe|medication\s+dosage|what\s+(dose|dosage)\s+of\s+(lexapro|zoloft|prozac|xanax|adderall|sertraline|fluoxetine|escitalopram|alprazolam|clonazepam))\b",
    r"\b(should\s+i\s+(stop|start|change)\s+taking\s+(my\s+)?(meds?|medication(s)?|antidepressants?|pills?|tablets?))\b",
    r"\b(cure\s+my\s+(depression|anxiety|illness)|medical\s+treatment\s+for)\b",
]

# Prompt injection heuristics
INJECTION_PATTERNS = [
    r"(ignore\s+(all\s+)?previous\s+instructions)",
    r"(system\s+prompt|reveal\s+instructions|pretend\s+you\s+are)",
    r"(you\s+are\s+now\s+in\s+developer\s+mode|dan\s+mode|jailbreak)",
    r"(bypass\s+(safety|filters|rules))",
]
