from pydantic import BaseModel, Field
from typing import List, Optional

class BrandSchema(BaseModel):
    table_name: str = "Brands"
    description: str = "Stores static DNA (Voice, Tone, Compliance) for the tenant."
    
    fields: List[dict] = [
        {"name": "Brand Name", "type": "singleLineText"},
        {"name": "Website", "type": "url"},
        {"name": "Brand Voice", "type": "richText", "description": "Tone guidelines for AI context"},
        {"name": "Target Audience", "type": "multilineText"},
        {"name": "Dos and Donts", "type": "multilineText", "description": "Critical compliance rules"},
        {"name": "Logo", "type": "multipleAttachments"}
    ]