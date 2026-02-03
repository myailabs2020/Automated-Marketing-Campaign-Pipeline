import asyncio
import logging
from typing import Dict, Any, Optional
from pydantic import BaseModel

# Import Infrastructure from Phase 1
from src.infrastructure.airtable.client import ResilientClient # Assuming you have this or SchemaManager
from src.config.settings import Settings

logger = logging.getLogger("ContextManager")

class CampaignContext(BaseModel):
    campaign_id: str
    brand_name: str
    brand_voice: str
    campaign_goal: str
    offer_details: str
    channels: list[str]

class ContextManager:
    """
    Fetches and unifies data from multiple Airtable tables
    to create a complete context for the AI.
    """
    def __init__(self):
        self.client = ResilientClient(Settings.airtable_api_key)
        self.base_id = Settings.base_id

    async def get_full_context(self, campaign_record_id: str) -> CampaignContext:
        logger.info(f"🔍 Fetching Context for Campaign: {campaign_record_id}")
        
        # 1. Fetch Campaign First (We need the Brand ID)
        camp_url = f"https://api.airtable.com/v0/{self.base_id}/{Tables.CAMPAIGNS}/{campaign_record_id}"
        camp_res = await self.client.request("GET", camp_url)
        camp_data = camp_res.json()['fields']
        
        # Validation
        if not camp_data.get('Brand'):
             raise ContextValidationError("Campaign is not linked to a Brand.")
        
        brand_id = camp_data['Brand'][0]
        
        # 2. Optimization: Fetch Brand details AND any other future dependencies in parallel
        # (Example: If we needed to fetch "Past Posts" for Few-Shot prompting, we'd add it here)
        brand_task = self.client.request("GET", f"https://api.airtable.com/v0/{self.base_id}/{Tables.BRANDS}/{brand_id}")
        
        # await asyncio.gather can be expanded here for more data sources
        results = await asyncio.gather(brand_task)
        brand_res = results[0]
        brand_data = brand_res.json()['fields']

        # VALIDATION LOGIC
        missing_fields = []
        
        # Check Brand
        if not brand_data.get('Brand Voice'):
            missing_fields.append("Brand Voice (in Brand Record)")
            
        # Check Campaign
        if not camp_data.get('Goal'):
            missing_fields.append("Goal (in Campaign Record)")
            
        if not camp_data.get('Channels'):
            missing_fields.append("Channels (Select at least one)")

        if missing_fields:
            error_msg = f"Missing required data: {', '.join(missing_fields)}"
            logger.warning(f"❌ Context Validation Failed: {error_msg}")
            raise ContextValidationError(error_msg)
        
        # 3. Fetch Brand Record
        brand_url = f"https://api.airtable.com/v0/{self.base_id}/Brands/{brand_id}"
        brand_res = await self.client.request("GET", brand_url)
        brand_data = brand_res.json()['fields']

        # 4. Construct Context Object
        return CampaignContext(
            campaign_id=campaign_record_id,
            brand_name=brand_data.get('Brand Name', 'Unknown'),
            brand_voice=brand_data.get('Brand Voice', 'Professional'),
            campaign_goal=camp_data.get('Goal', ''),
            offer_details=camp_data.get('Offer Details', ''),
            channels=camp_data.get('Channels', [])
        )