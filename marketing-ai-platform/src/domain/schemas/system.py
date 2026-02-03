from pydantic import BaseModel
from typing import List

class SystemPromptSchema(BaseModel):
    table_name: str = "System_Prompts"
    fields: List[dict] = [
        {"name": "Prompt_ID", "type": "singleLineText"},
        {"name": "System_Message", "type": "multilineText"},
        {"name": "JSON_Schema", "type": "multilineText", "description": "Enforced output structure"}
    ]

class LogSchema(BaseModel):
    table_name: str = "System_Logs"
    fields: List[dict] = [
        {"name": "Timestamp", "type": "dateTime", "options": {"timeZone": "client", "dateFormat": "Local"}},
        {"name": "Error Message", "type": "multilineText"},
        {"name": "Campaign ID", "type": "singleLineText"},
        {"name": "Status", "type": "singleLineText"}
    ]