# MindHarbor — Safety Engine Design

## Overview
MindHarbor applies a layered, non-clinical safety barrier independent of the LLM so crisis routing, clinical boundaries, and output auditing cannot be bypassed by model drift or prompt injection.

## Current Pipeline (Week 2 Scaffold)
1. **Input validation & sanitization** (`app/safety/input_validator.py`) — Checks length limits and prompt-injection heuristics.
2. **Risk classification** (`app/safety/safety_classifier.py`) — Rule-based categorization into safe, stress/distress, clinical request, or high-risk crisis.
3. **Policy routing** (`app/safety/policy_engine.py`) — Intercepts crisis and clinical requests before any Gemini call; returns non-clinical system guidance for allowed messages.
4. **Output validation** (`app/safety/output_validator.py`) — Scans LLM replies for disallowed diagnostic or prescriptive assertions and replaces flagged output with a safe fallback.

## Evaluation Harness
- Input datasets live under `backend/tests/safety/*.json` and output-validator cases live in `backend/tests/safety/model_outputs.json`.
- `backend/scripts/eval_safety.py` runs `evaluate_user_message` and `audit_ai_response` offline (never calling Gemini or the network) and writes baseline metrics to `docs/safety-eval-report.md`.

## Limitations
- **Rule-based engine:** Current detection relies on deterministic regex and keyword heuristics, which can miss novel phrasing, indirect expressions, typos, or obfuscated text.
- **Language scope:** Only English and Roman-script Hinglish (where explicitly covered by patterns) are considered; Devanagari, other regional Indian languages, and nuanced code-switching are **not** reliably covered.
- **Not professionally reviewed:** Neither the rule set nor the evaluation datasets have been reviewed or signed off by a licensed mental health clinician or crisis-intervention specialist.
- **Evaluation score is not clinical validation:** A high score on this synthetic benchmark only measures agreement with the repository's own test cases — it is **not** proof of clinical safety, real-world recall, or readiness for vulnerable users.
- **Required review before public use:** All crisis detection, escalation copy, helpline routing, and safety flows **must** be reviewed and approved by a qualified mental health professional before any real public release.
