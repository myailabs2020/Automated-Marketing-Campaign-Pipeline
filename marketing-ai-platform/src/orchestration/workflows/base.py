import logging
import traceback
from abc import ABC, abstractmethod
from typing import Optional
from src.infrastructure.airtable.client import ResilientClient
from src.config.settings import Settings

logger = logging.getLogger("WorkflowEngine")

class WorkflowLockError(Exception):
    """Raised when a workflow is already running for this record."""
    pass

class BaseWorkflow(ABC):
    def __init__(self, client: Optional[ResilientClient] = None):
        self.client = client or ResilientClient(Settings.airtable_api_key)
        self.base_id = Settings.base_id

    async def update_status(self, table: str, record_id: str, status: str, logs: str = None):
        """Helper to update Airtable status safely."""
        payload = {"fields": {"Status": status}}
        if logs:
            # Assuming you have a 'System Logs' or 'Notes' field in the record
            # Or writing to a specific Logs table.
            # Here we append to a hypothetical 'Log' field for simplicity
            pass 
        
        url = f"https://api.airtable.com/v0/{self.base_id}/{table}/{record_id}"
        await self.client.request("PATCH", url, json=payload)

    async def _acquire_lock(self, table: str, record_id: str) -> bool:
        """
        Check if the record is free to be processed.
        Returns True if lock acquired, raises Exception if locked.
        """
        # 1. Fetch current status
        url = f"https://api.airtable.com/v0/{self.base_id}/{table}/{record_id}"
        response = await self.client.request("GET", url)
        record = response.json()
        current_status = record['fields'].get('Status', '')

        # 2. Check for active processing states
        # You should define these states in a config or enum
        LOCKED_STATES = ["Generating Strategy", "Generating Assets", "Processing"]
        
        if current_status in LOCKED_STATES:
            logger.warning(f"🔒 Lock contention: {record_id} is {current_status}")
            raise WorkflowLockError(f"Record is currently locked (Status: {current_status})")
            
        return True
    
    async def execute(self, record_id: str, table_name: str = "Campaigns", **kwargs):
        """
        The Template Method Pattern.
        Wraps the logic in a safety net.
        """
        try:
            logger.info(f"▶️ Executing Workflow for {record_id}")
            await self._acquire_lock(table_name, record_id)
            
            # 1. Update Status to Processing
            await self.update_status(table_name, record_id, "Generating...")
            
            # 2. Run actual logic
            result = await self.run_logic(record_id, **kwargs)
            
            # 3. Success State is handled inside run_logic usually, 
            # but we can ensure completion here if needed.
            return result

        except Exception as e:
            # 4. SAFETY NET: Catch crash and report to Airtable
            error_msg = f"System Error: {str(e)}"
            stack_trace = traceback.format_exc()
            logger.error(f"❌ Workflow Crashed: {stack_trace}")
            
            # Update Record so user knows it failed
            await self.update_status(table_name, record_id, "Error", logs=error_msg)
            
            # Re-raise to alert monitoring systems
            raise e

    @abstractmethod
    async def run_logic(self, record_id: str, **kwargs):
        """Subclasses must implement this."""
        pass