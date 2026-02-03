import pytest
import os
from src.intelligence.core.llm_gateway import LLMGateway
from src.intelligence.definitions.strategy import StrategyPrompt, StrategyOutput
from src.intelligence.definitions.social import SocialPrompt, SocialOutput

# Pytest mark to skip this in regular unit tests if no API key (don't break build)
@pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="No OpenAI API Key found")
@pytest.mark.asyncio
class TestIntelligenceLayer:
    
    async def setup_method(self):
        self.gateway = LLMGateway()

    async def test_strategy_prompt_validity(self):
        """
        Validates that StrategyPrompt + GPT-4o yields valid Pydantic models.
        """
        prompt = StrategyPrompt()
        mock_input = "Client: Nike. Goal: Sell shoes. Time: 2 weeks."
        
        # Act
        result = await self.gateway.generate(
            system_message=prompt.SYSTEM_MESSAGE,
            user_input=mock_input,
            config=prompt.CONFIG,
            schema=prompt.JSON_SCHEMA
        )
        
        # Assert - Pydantic Validation
        # This will raise validation error if AI output is bad
        validated = StrategyOutput.model_validate(result.data)
        
        assert len(validated.weekly_plan) > 0
        assert result.usage.total_tokens > 0
        print(f"\n💰 Cost: ${result.usage.estimated_cost_usd:.4f}")

    async def test_social_prompt_validity(self):
        """
        Validates SocialPrompt output structure.
        """
        prompt = SocialPrompt()
        mock_input = "Platform: Twitter. Context: New feature launch."
        
        result = await self.gateway.generate(
            system_message=prompt.SYSTEM_MESSAGE,
            user_input=mock_input,
            config=prompt.CONFIG,
            schema=prompt.JSON_SCHEMA
        )
        
        validated = SocialOutput.model_validate(result.data)
        assert len(validated.posts) > 0