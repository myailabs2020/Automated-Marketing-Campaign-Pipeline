import asyncio
import logging
from fastapi import APIRouter, BackgroundTasks, Request, HTTPException, Header
from pydantic import BaseModel
from src.orchestration.workflows.strategy import StrategyWorkflow
from src.orchestration.workflows.assets import AssetWorkflow
from fastapi import Depends
from src.orchestration.api.dependencies import get_airtable_client
from src.infrastructure.airtable.client import AsyncResilientClient
from arq import create_pool
from arq.connections import RedisSettings
from src.config.settings import Settings


router = APIRouter()
logger = logging.getLogger("Router")

# Create Redis Pool (In real app, do this in @app.on_event("startup"))
redis_pool = None

# Concurrency Limiter: Max 5 concurrent workflows per container
# This protects memory usage and rate limits
WORKFLOW_SEMAPHORE = asyncio.Semaphore(5)

class TriggerRequest(BaseModel):
    campaign_id: str

async def _safe_execution_wrapper(workflow_instance, record_id: str, request_id: str):
    """
    Wraps the background task with a semaphore and context propagation.
    """
    async with WORKFLOW_SEMAPHORE:
        logger.info(f"🚦 Starting task {request_id} (Slots remaining: {WORKFLOW_SEMAPHORE._value})")
        try:
            await workflow_instance.execute(record_id)
        except Exception:
            # Exception already handled/logged in BaseWorkflow
            pass

@router.on_event("startup")
async def startup():
    global redis_pool
    redis_pool = await create_pool(RedisSettings(host=Settings.redis_host, port=Settings.redis_port))

@router.post("/generate-strategy")
async def trigger_strategy(req: TriggerRequest, request: Request):
    req_id = getattr(request.state, "request_id", "unknown")
    
    # Enqueue Job to Redis (Durable)
    await redis_pool.enqueue_job('job_generate_strategy', req.campaign_id)
    
    return {
        "status": "queued", 
        "mode": "durable",
        "request_id": req_id
    }