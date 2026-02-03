from abc import ABC, abstractmethod
from typing import Type, Any, Dict, Optional
from pydantic import BaseModel

class ModelConfig(BaseModel):
    model: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 1.0

class BasePrompt(ABC):
    """
    Enterprise Interface for all AI Prompts.
    """
    @property
    @abstractmethod
    def PROMPT_ID(self) -> str: pass

    @property
    @abstractmethod
    def VERSION(self) -> str: pass

    @property
    @abstractmethod
    def SYSTEM_MESSAGE(self) -> str: pass

    @property
    def CONFIG(self) -> ModelConfig:
        return ModelConfig()

    def render_system_message(self, **kwargs) -> str:
        """
        Allows dynamic variable injection into System Prompts.
        e.g., Injecting 'Today's Date' or 'Banned Words'.
        """
        # Simple format for now, can be upgraded to Jinja2
        try:
            return self.SYSTEM_MESSAGE.format(**kwargs)
        except KeyError:
            # Fallback if no variables needed
            return self.SYSTEM_MESSAGE