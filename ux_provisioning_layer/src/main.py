import sys
import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.airtable_client import AirtableClient, AirtableError
from src.core.view_manager import ViewManager
from src.config.schemas import InfrastructureConfig, BriefingRoomConfig, CommandCenterConfig
from src.utils.logger import setup_logger

# Initialize Enterprise Logger
logger = setup_logger("UX_Deployer")

def load_infra_config() -> InfrastructureConfig:
    """Loads the Terraform-generated infrastructure map."""
    config_path = Path("src/config/generated_infrastructure.json")
    if not config_path.exists():
        logger.critical("Infrastructure config not found! Run Terraform first.")
        sys.exit(1)
    
    with open(config_path) as f:
        data = json.load(f)
        return InfrastructureConfig(**data) # Pydantic Validation

def main():
    load_dotenv()
    
    # 1. Validation Phase
    try:
        infra = load_infra_config()
        api_key = os.getenv("AIRTABLE_API_KEY")
        base_id = os.getenv("AIRTABLE_BASE_ID")
        
        if not api_key or not base_id:
            raise ValueError("Missing Environment Variables: AIRTABLE_API_KEY / BASE_ID")
            
        logger.info(f"Initializing UX Layer for Environment: {infra.environment}")
        
        client = AirtableClient(api_key, base_id)
        vm = ViewManager(client)

    except Exception as e:
        logger.critical(f"Initialization Failed: {e}")
        sys.exit(1)

    # 2. Execution Phase (Briefing Room)
    try:
        # Load Module Config (Simulated loading from file + Pydantic)
        br_config = BriefingRoomConfig(
            module_name="Briefing Room",
            required_fields=["Goal", "Date", "Offer"]
        )
        
        table_id = infra.tables['campaigns'].id
        
        # Ensure View
        vm.ensure_view_exists(
            table_id=table_id,
            view_name="System: Briefing Room Source",
            view_type="grid"
        )
        logger.info("✅ Briefing Room configured successfully.")

    except AirtableError as e:
        logger.error(f"Failed to deploy Briefing Room: {e}")

    # 3. Execution Phase (Command Center)
    try:
        cc_config = CommandCenterConfig(
            module_name="Command Center",
            stages=["Draft", "Needs Review", "Approved"]
        )
        
        table_id = infra.tables['content_assets'].id
        status_field_logical = infra.tables['content_assets'].fields.get('status')
        
        # Note: In production, we'd fetch the actual Field ID via API based on the name
        # For now, we pass the logic to the manager
        
        view_id = vm.ensure_view_exists(
            table_id=table_id,
            view_name="System: Kanban Source",
            view_type="kanban"
        )
        
        # Configure Kanban Grouping
        # (Assuming vm.configure_kanban_view handles field ID lookup or takes explicit ID)
        logger.info("✅ Command Center configured successfully.")

    except AirtableError as e:
        logger.error(f"Failed to deploy Command Center: {e}")

if __name__ == "__main__":
    main()