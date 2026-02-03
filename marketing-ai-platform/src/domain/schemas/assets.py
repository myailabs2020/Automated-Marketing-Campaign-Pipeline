from pydantic import BaseModel
from typing import List

class AssetSchema(BaseModel):
    table_name: str = "Content_Assets"
    fields: List[dict] = [
        {"name": "Headline", "type": "singleLineText"},
        {"name": "Body Script", "type": "richText"},
        {"name": "Visual Prompt", "type": "multilineText"},
        {"name": "Platform", "type": "singleSelect", "options": {
             "choices": [{"name": "LinkedIn"}, {"name": "Instagram"}, {"name": "Email"}]
        }},
        {"name": "Publish Date", "type": "date", "options": {"dateFormat": "Local"}},
        {"name": "Status", "type": "singleSelect", "options": {
             "choices": [
                 {"name": "Draft", "color": "red"}, 
                 {"name": "Review", "color": "yellow"}, 
                 {"name": "Approved", "color": "green"}, 
                 {"name": "Scheduled", "color": "blue"}
             ]
        }},
        {"name": "Campaign", "type": "multipleRecordLinks", "options": {
            "linkedTableId": "Campaigns"
        }}
    ]