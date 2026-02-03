from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Union

class AirtableField(BaseModel):
    name: str
    type: str
    description: Optional[str] = None
    options: Optional[Dict] = None

    class Config:
        use_enum_values = True

# Specific Field Types for strict validation
class SingleLineText(AirtableField):
    type: str = "singleLineText"

class LongText(AirtableField):
    type: str = "multilineText"

class RichText(AirtableField):
    type: str = "richText"

class SelectOption(BaseModel):
    name: str
    color: Optional[str] = "blue"

class SingleSelect(AirtableField):
    type: str = "singleSelect"
    options: Dict[str, List[SelectOption]]

    @validator('options', pre=True)
    def format_options(cls, v):
        # Helper to convert list of dicts to Airtable structure
        if isinstance(v, list): 
            return {"choices": v}
        return v

class RecordLink(AirtableField):
    type: str = "multipleRecordLinks"
    options: Dict[str, str]  # {"linkedTableId": "..."}

class DateField(AirtableField):
    type: str = "date"
    options: Dict = {"dateFormat": "Local"}