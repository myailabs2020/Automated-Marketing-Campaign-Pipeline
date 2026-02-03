import asyncio
import logging
from arq import create_pool
from arq.connections import RedisSettings

from src.orchestration.workflows.strategy import StrategyWorkflow
from src.orchestration.workflows.assets import AssetWorkflow
from src.orchestration.api.dependencies import get_airtable_client
from src.config.settings import Settings

logger = logging.getLogger("Worker")

async def startup(ctx):
    """Initialize resources when worker starts"""
    logger.info("👷 Worker Process Starting...")
    # Initialize the Singleton Client in the Worker Process
    ctx['airtable_client'] = get_airtable_client()

async def shutdown(ctx):
    await ctx['airtable_client'].close()

async def job_generate_strategy(ctx, campaign_id: str):
    logger.info(f"👷 Processing Strategy Job: {campaign_id}")
    workflow = StrategyWorkflow(client=ctx['airtable_client'])
    await workflow.execute(campaign_id)

async def job_generate_assets(ctx, campaign_id: str):
    logger.info(f"👷 Processing Asset Job: {campaign_id}")
    workflow = AssetWorkflow(client=ctx['airtable_client'])
    await workflow.execute(campaign_id)

# ARQ Worker Settings
class WorkerSettings:
    functions = [job_generate_strategy, job_generate_assets]
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings(
        host=Settings.redis_host, 
        port=Settings.redis_port
    )