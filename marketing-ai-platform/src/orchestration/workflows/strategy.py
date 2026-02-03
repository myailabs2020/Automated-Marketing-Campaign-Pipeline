from src.orchestration.workflows.base import BaseWorkflow
from src.orchestration.services.context_manager import ContextManager
from src.intelligence.core.llm_gateway import LLMGateway
from src.intelligence.definitions.strategy import StrategyPrompt, StrategyOutput

class StrategyWorkflow(BaseWorkflow):
    def __init__(self, client: AsyncResilientClient, gateway: LLMGateway = None):
        super().__init__(client) 
        self.gateway = gateway or LLMGateway()
        self.ctx_manager = ContextManager(self.client)

    async def run_logic(self, campaign_id: str, **kwargs):
        await self.update_status("Campaigns", campaign_id, "Fetching Context...")
        # 1. Fetch Context
        context = await self.ctx_manager.get_full_context(campaign_id)

        await self.update_status("Campaigns", campaign_id, "AI Thinking...")
        
        # 2. Prepare Prompt
        prompt = StrategyPrompt()
        user_input = (
            f"Brand: {context.brand_name}\n"
            f"Voice: {context.brand_voice}\n"
            f"Goal: {context.campaign_goal}\n"
            f"Offer: {context.offer_details}\n"
            f"Duration: 4 Weeks"
        )

        # 3. Generate
        result = await self.gateway.generate(
            system_message=prompt.SYSTEM_MESSAGE,
            user_input=user_input,
            config=prompt.CONFIG,
            response_model=StrategyOutput
        )

        await self.update_status("Campaigns", campaign_id, "Saving Data...")
        # 4. Format Output
        summary_text = f"**Goal:** {result.data.campaign_summary}\n\n"
        for week in result.data.weekly_plan:
            summary_text += f"**W{week.week_number} ({week.theme_title}):** {week.focus_angle}\n"

        # 5. Save & Approve
        # We use the BaseWorkflow's client, but specific logic here
        url = f"https://api.airtable.com/v0/{self.base_id}/Campaigns/{campaign_id}"
        await self.client.request("PATCH", url, json={
            "fields": {
                "Status": "Strategy Review",
                "Strategy Summary": summary_text
            }
        })
        await self.update_status("Campaigns", campaign_id, "Strategy Review")
        return result.data