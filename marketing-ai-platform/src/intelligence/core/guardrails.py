import logging
from typing import List
from pydantic import BaseModel

logger = logging.getLogger("Guardrails")

class SafetyConfig(BaseModel):
    banned_words: List[str] = []
    required_phrases: List[str] = []
    max_sentiment_negativity: float = 0.8 # Placeholder for sentiment analysis

class ContentGuardrail:
    def __init__(self, config: SafetyConfig):
        self.config = config

    def validate_content(self, text: str) -> bool:
        """
        Checks text against brand safety rules.
        """
        text_lower = text.lower()
        
        # 1. Banned Words Check
        for word in self.config.banned_words:
            if word.lower() in text_lower:
                logger.warning(f"🛡️ Guardrail Triggered: Found banned word '{word}'")
                raise ValueError(f"Content contains banned term: {word}")

        # 2. Compliance Check (Example)
        if "guaranteed" in text_lower and "result" in text_lower:
             logger.warning("🛡️ Guardrail Triggered: Compliance Risk (Guarantees)")
             raise ValueError("Content makes absolute claims (Guaranteed Results), which is non-compliant.")

        return True

    def scan_object(self, pydantic_obj: BaseModel):
        """
        Recursively scans all string fields in a Pydantic object.
        """
        data = pydantic_obj.model_dump()
        self._scan_dict(data)

    def _scan_dict(self, data: dict):
        for key, value in data.items():
            if isinstance(value, str):
                self.validate_content(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        self._scan_dict(item)
                    elif isinstance(item, str):
                        self.validate_content(item)