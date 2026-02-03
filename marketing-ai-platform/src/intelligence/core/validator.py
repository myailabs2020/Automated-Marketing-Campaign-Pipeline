import logging
from typing import Type, Dict, Any
from pydantic import BaseModel

from src.intelligence.core.llm_gateway import LLMGateway
from src.intelligence.definitions.base import BasePrompt

logger = logging.getLogger("PromptValidator")

class PromptValidator:
    """
    Testbed Engine: Validates that prompts produce schema-compliant data.
    Acts as the 'Unit Test Runner' for Intelligence.
    """
    def __init__(self):
        self.gateway = LLMGateway()

    async def test_prompt(
        self, 
        prompt_class: Type[BasePrompt], 
        output_model: Type[BaseModel], 
        mock_input: str
    ) -> Dict[str, Any]:
        """
        Executes a prompt against a mock input using the Enterprise Gateway.
        
        Args:
            prompt_class: The class defining the prompt (e.g., StrategyPrompt)
            output_model: The Pydantic model class expected as output (e.g., StrategyOutput)
            mock_input: Simulated user brief
            
        Returns:
            Dict containing success status, data, metrics, or error details.
        """
        # Instantiate the prompt to access instance properties (like CONFIG)
        prompt = prompt_class()
        
        logger.info(f"🧪 Testing Prompt: {prompt.PROMPT_ID} (v{prompt.VERSION})")

        try:
            # Call Gateway with Native Structured Output support
            # Note: We pass the 'output_model' class, not a JSON schema dict.
            result = await self.gateway.generate(
                system_message=prompt.SYSTEM_MESSAGE,
                user_input=mock_input,
                config=prompt.CONFIG,
                response_model=output_model
            )

            logger.info(f"✅ Validation Passed for {prompt.PROMPT_ID}")
            logger.info(f"   💰 Cost: ${result.usage.estimated_cost_usd:.4f} | ⏱️ {result.latency_ms:.0f}ms")

            return {
                "success": True,
                "data": result.data.model_dump(), # Convert Pydantic to Dict for serialization
                "metrics": {
                    "cost": result.usage.estimated_cost_usd,
                    "tokens": result.usage.total_tokens,
                    "latency": result.latency_ms,
                    "cached": "(Cached)" in result.model_used
                },
                "error": None
            }

        except Exception as e:
            logger.error(f"❌ Validation Failed for {prompt.PROMPT_ID}: {str(e)}")
            return {
                "success": False,
                "data": None,
                "metrics": {},
                "error": str(e)
            }