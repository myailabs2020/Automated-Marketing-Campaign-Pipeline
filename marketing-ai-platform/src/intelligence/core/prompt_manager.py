import json
import logging
from src.config.settings import Settings
from src.infrastructure.http_client import AsyncResilientClient
from src.infrastructure.airtable.schema_manager import AirtableSchemaManager

# Import the definitions
from src.intelligence.definitions.strategy import StrategyPrompt
from src.intelligence.definitions.social import SocialPrompt
from src.intelligence.definitions.influencer import InfluencerPrompt
from src.intelligence.definitions.base import BasePrompt

logger = logging.getLogger(__name__)

class PromptSeeder:
    def __init__(self):
        self.client = AsyncResilientClient(Settings.airtable_api_key)
        self.base_id = Settings.base_id
        # We need the ID of the System_Prompts table. 
        # In a real app, we might query it by name, but here we assume we can fetch it.
        self.table_name = "System_Prompts"

    async def _get_record_id_by_prompt_id(self, prompt_id: str) -> str | None:
        """Find if a prompt already exists to update it."""
        formula = f"{{Prompt_ID}}='{prompt_id}'"
        url = f"https://api.airtable.com/v0/{self.base_id}/{self.table_name}?filterByFormula={formula}"
        
        response = await self.client.request("GET", url)
        records = response.json().get("records", [])
        return records[0]["id"] if records else None

    async def sync_prompts(self):
        # List of classes
        prompt_classes = [StrategyPrompt, SocialPrompt, InfluencerPrompt]
        
        logger.info(f"🧠 Syncing {len(prompt_classes)} prompts...")
        
        for PromptClass in prompt_classes:
            # Instantiate to access properties
            prompt = PromptClass()
            
            # Prepare Payload with Enterprise Metadata
            fields = {
                "Prompt_ID": prompt.PROMPT_ID,
                "System_Message": prompt.SYSTEM_MESSAGE.strip(),
                "JSON_Schema": json.dumps(prompt.JSON_SCHEMA, indent=2),
                "Version": prompt.VERSION,
                "Config": json.dumps(prompt.CONFIG.model_dump())
            }
            
            # Check Existence
            record_id = await self._get_record_id_by_prompt_id(prompt.PROMPT_ID)
            
            url = f"https://api.airtable.com/v0/{self.base_id}/{self.table_name}"
            
            if record_id:
                # Update (PATCH)
                logger.info(f"   🔄 Updating {prompt.PROMPT_ID}...")
                await self.client.request("PATCH", f"{url}/{record_id}", json={"fields": fields})
            else:
                # Create (POST)
                logger.info(f"   ➕ Creating {prompt.PROMPT_ID}...")
                await self.client.request("POST", url, json={"fields": fields})
                
        logger.info("✅ Prompt Sync Complete.")