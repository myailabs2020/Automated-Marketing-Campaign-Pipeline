from typing import List
from src.domain.field_types import (
    AirtableField, SingleLineText, LongText, RichText, 
    SingleSelect, SelectOption, RecordLink
)

class CampaignSchema:
    table_name: str = "Campaigns"
    description: str = "Central hub for marketing initiatives."
    
    # Now defined as a list of Objects, not dicts
    fields: List[AirtableField] = [
        SingleLineText(name="Campaign Name"),
        SingleSelect(
            name="Status",
            options=[
                SelectOption(name="Planning", color="blue"),
                SelectOption(name="Generating", color="yellow"),
                SelectOption(name="Review", color="orange"),
                SelectOption(name="Approved", color="green"),
                SelectOption(name="Completed", color="gray")
            ]
        ),
        LongText(name="Goal"),
        RichText(name="Offer Details"),
        RecordLink(
            name="Brand",
            options={"linkedTableId": "Brands"} # Resolved by MigrationService
        )
    ]