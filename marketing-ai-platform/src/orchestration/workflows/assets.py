import asyncio
import logging
from typing import List

from src.orchestration.workflows.base import BaseWorkflow
from src.orchestration.services.context_manager import ContextManager
from src.intelligence.core.llm_gateway import LLMGateway
from src.intelligence.definitions.social import SocialPrompt, SocialOutput, SocialPost

# Define a specific prompt for Newsletter if you haven't yet
# from src.intelligence.definitions.newsletter import NewsletterPrompt

logger = logging.getLogger("AssetWorkflow")

class AssetWorkflow(BaseWorkflow):
    def __init__(self, client: AsyncResilientClient, gateway: LLMGateway = None):
        super().__init__(client) 
        self.gateway = gateway or LLMGateway()
        self.ctx_manager = ContextManager(self.client)

    async def run_logic(self, campaign_id: str, **kwargs):
        # 1. Fetch Approved Strategy & Context
        context = await self.ctx_manager.get_full_context(campaign_id)
        
        # Ideally, fetch the 'Strategy Summary' from the record or kwargs
        # For now, we assume it's passed or re-generated. 
        # In prod, you'd fetch the 'Strategy Summary' field from Airtable.
        strategy_summary = kwargs.get('strategy_summary', "See Campaign Goal")

        # 2. Prepare Parallel Tasks
        tasks = []
        
        # Social Channels
        for channel in context.channels:
            # Map channel string to a Prompt Type (Simple Factory)
            if channel in ["LinkedIn", "Twitter", "Instagram"]:
                tasks.append(self._generate_channel_assets(context, channel, strategy_summary))
            elif channel == "Newsletter":
                # tasks.append(self._generate_newsletter(...))
                pass

        # 3. Execute in Parallel (Fan-Out)
        logger.info(f"⚡ Fan-out started: {len(tasks)} channels")
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 4. Error Aggregation (Partial Failure Handling)
        success_count = 0
        errors = []
        
        for res in results:
            if isinstance(res, Exception):
                errors.append(str(res))
            else:
                success_count += 1

        # 5. Final Status Update
        final_status = "Assets Generated" if not errors else "Partial Success"
        log_msg = f"Generated {success_count} channels. Errors: {'; '.join(errors)}"
        
        await self.update_status("Campaigns", campaign_id, final_status, logs=log_msg)
        return {"generated": success_count, "errors": errors}

    async def _generate_channel_assets(self, context, platform: str, strategy: str):
        """
        Isolated generation unit for a single channel.
        """
        try:
            logger.info(f"   🎨 Generating {platform}...")
            prompt = SocialPrompt()
            
            # Dynamic Injection
            user_input = (
                f"Platform: {platform}\n"
                f"Campaign Goal: {context.campaign_goal}\n"
                f"Strategy: {strategy}\n"
                f"Brand Voice: {context.brand_voice}"
            )
            
            # Call AI
            result = await self.gateway.generate(
                system_message=prompt.SYSTEM_MESSAGE,
                user_input=user_input,
                config=prompt.CONFIG,
                response_model=SocialOutput
            )
            
            # Batch Write to Airtable (Assets Table)
            # Optimization: Use Airtable's Batch Create API (10 records per call)
            records_payload = []
            for post in result.data.posts:
                records_payload.append({
                    "fields": {
                        "Headline": post.hook_headline,
                        "Body Script": post.body_copy,
                        "Platform": platform,
                        "Status": "Review", # Human Gate
                        "Campaign": [context.campaign_id],
                        "Visual Prompt": post.visual_description
                    }
                })
            
            # Chunking 10 at a time (Airtable Limit)
            chunk_size = 10
            for i in range(0, len(records_payload), chunk_size):
                batch = records_payload[i:i + chunk_size]
                url = f"https://api.airtable.com/v0/{self.base_id}/Content_Assets"
                await self.client.request("POST", url, json={"records": batch})

            return True

        except Exception as e:
            logger.error(f"   ❌ Failed to generate {platform}: {e}")
            raise e # Re-raise to be caught by gather