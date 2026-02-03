from pydantic import BaseModel, Field
from typing import List, Optional

class SocialPost(BaseModel):
    platform: str
    hook_headline: str
    body_copy: str
    call_to_action: str
    visual_description: str = Field(..., description="Prompt for the design team")
    hashtags: List[str]

class SocialOutput(BaseModel):
    posts: List[SocialPost]

class SocialPrompt:
    PROMPT_ID = "SOCIAL_GEN_MULTI_V1"
    
    SYSTEM_MESSAGE = """
    You are an expert Social Media Manager.
    Generate a batch of posts based on the provided Weekly Strategy.
    
    Inputs provided:
    - Platform (LinkedIn/Twitter/IG)
    - Week Theme
    - Brand Voice
    
    Output: JSON Array of posts.
    """
    
    JSON_SCHEMA = SocialOutput.model_json_schema()