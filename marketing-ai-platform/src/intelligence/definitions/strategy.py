import json
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from src.intelligence.definitions.base import BasePrompt, ModelConfig

# --- Output Schemas (Same as before) ---
class WeeklyTheme(BaseModel):
    week_number: int
    theme_title: str
    focus_angle: str
    hook_concepts: List[str]

class StrategyOutput(BaseModel):
    campaign_summary: str
    weekly_plan: List[WeeklyTheme]

# --- Enterprise Prompt Definition ---
class StrategyPrompt(BasePrompt):
    PROMPT_ID = "STRATEGY_GEN"
    VERSION = "1.0.0" # SemVer for Prompts
    
    # Specific Config for Strategy (Needs more creativity -> higher temp)
    CONFIG = ModelConfig(
        model="gpt-4o",
        temperature=0.8,
        max_tokens=3000
    )

    SYSTEM_MESSAGE = """
    You are a CMO for a Fortune 500 company.
    Analyze the provided Campaign Brief and Brand Voice.
    Goal: Create a 4-week content strategy.
    Constraints: Output strict JSON. Focus on high-conversion hooks.
    """
    
    @property
    def JSON_SCHEMA(self) -> Dict[str, Any]:
        return StrategyOutput.model_json_schema()
    
    @property
    def EXAMPLES(self) -> List[Dict[str, str]]:
        return [
            {
                "input": "Client: GymShark. Goal: Awareness.",
                "output": json.dumps({
                    "campaign_summary": "High energy fitness challenge...",
                    "weekly_plan": [...]
                })
            }
        ]