import tiktoken
import logging

logger = logging.getLogger("TokenManager")

class TokenManager:
    def __init__(self, model_name: str = "gpt-4o"):
        try:
            self.encoding = tiktoken.encoding_for_model(model_name)
        except KeyError:
            self.encoding = tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        return len(self.encoding.encode(text))

    def truncate_to_limit(self, text: str, limit: int = 4000) -> str:
        """
        Smart truncation that respects token limits.
        """
        tokens = self.encoding.encode(text)
        if len(tokens) <= limit:
            return text
        
        logger.warning(f"✂️ Input truncated: {len(tokens)} -> {limit} tokens")
        truncated_tokens = tokens[:limit]
        return self.encoding.decode(truncated_tokens) + "... [Truncated]"