from pydantic import BaseModel, Field

class OutreachMessage(BaseModel):
    stage: str = Field(..., description="Cold, FollowUp1, or Offer")
    subject_line: str
    body_text: str

class InfluencerKitOutput(BaseModel):
    ideal_influencer_persona: str
    vetting_criteria: list[str]
    outreach_sequence: list[OutreachMessage]

class InfluencerPrompt:
    PROMPT_ID = "INFLUENCER_KIT_V1"
    
    SYSTEM_MESSAGE = """
    Act as an Influencer Marketing Manager.
    Create an outreach kit for the campaign.
    
    Tone: Professional yet persuasive.
    Constraint: Output strictly as JSON.
    """
    
    JSON_SCHEMA = InfluencerKitOutput.model_json_schema()