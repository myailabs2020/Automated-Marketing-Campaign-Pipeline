from typing import Dict
from pydantic import BaseModel

class ModelPricing(BaseModel):
    input_rate: float
    output_rate: float

# Enterprise Configuration: Centralized pricing registry
# In production, this could be loaded from a DB or YAML file
PRICING_REGISTRY: Dict[str, ModelPricing] = {
    "gpt-4o": ModelPricing(input_rate=5.00, output_rate=15.00),
    "gpt-4o-mini": ModelPricing(input_rate=0.15, output_rate=0.60),
    "claude-3-5-sonnet-20240620": ModelPricing(input_rate=3.00, output_rate=15.00)
}