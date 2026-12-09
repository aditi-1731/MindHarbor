"""
MindHarbor Gemini AI Service.
Integrates google-genai SDK strictly on the backend with non-clinical system instructions
and graceful fallback.
"""

import logging
from typing import Optional, List, Dict, Any
from app.core.config import settings

logger = logging.getLogger(__name__)

FALLBACK_REFLECTIVE_RESPONSES = [
    (
        "Thank you for sharing your thoughts so openly. It takes courage to pause and check in with yourself. "
        "When you notice these feelings arising, what is one kind thing you can offer yourself today, "
        "even if it's as small as a warm cup of tea or a moment of quiet?"
    ),
    (
        "I hear you, and it sounds like you've been holding quite a bit lately. "
        "Remember that thoughts and feelings are like weather patterns—they can feel heavy, but they move through us. "
        "Would you like to try a short 2-minute breathing exercise, or simply write down more of what's on your mind?"
    ),
    (
        "Thank you for reflecting on this. Noticing what triggers our stress or energy shifts is a wonderful first step. "
        "If you were speaking to a dear friend experiencing this exact same situation, what gentle words would you share with them?"
    ),
]


class GeminiCompanionService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self._client: Optional[Any] = None

    def _get_client(self) -> Optional[Any]:
        """Lazily import and initialize the Gemini client on first call."""
        if self._client is not None:
            return self._client
        if not self.api_key:
            return None
        try:
            from google import genai
            self._client = genai.Client(api_key=self.api_key)
        except Exception as e:
            logger.warning(f"Could not initialize google-genai Client: {e}")
        return self._client

    def generate_reflection(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generates empathetic, non-clinical reflection response.
        Falls back to curated grounding reflection if API call encounters issues.
        """
        client = self._get_client()
        if not client:
            return FALLBACK_REFLECTIVE_RESPONSES[0]

        try:
            # Build context prompt
            history_lines = []
            if conversation_history:
                for msg in conversation_history[-6:]:  # Keep recent context window
                    role = "User" if msg.get("role") == "user" else "Companion"
                    history_lines.append(f"{role}: {msg.get('content')}")

            full_prompt = (
                f"Previous reflection context:\n" + "\n".join(history_lines) + f"\nUser: {user_message}\nCompanion:"
                if history_lines else user_message
            )

            from google.genai import types

            # Using modern google-genai SDK
            # Attempt with gemini-2.5-flash or gemini-2.0-flash
            models_to_try = [settings.GEMINI_MODEL, "gemini-2.0-flash", "gemini-1.5-flash"]
            last_err = None

            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=full_prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt,
                            temperature=0.7,
                            max_output_tokens=700,
                        )
                    )
                    if response and response.text:
                        return response.text.strip()
                except Exception as ex:
                    last_err = ex
                    continue

            logger.error(f"Gemini API calls exhausted: {last_err}")
            # Graceful fallback response
            return FALLBACK_REFLECTIVE_RESPONSES[0]

        except Exception as e:
            logger.error(f"Error generating reflection with Gemini: {e}")
            return FALLBACK_REFLECTIVE_RESPONSES[1]


gemini_service = GeminiCompanionService()
