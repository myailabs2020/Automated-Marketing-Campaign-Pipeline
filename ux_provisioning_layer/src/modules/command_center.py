# Logic specific to Kanban Content Assets
# src/modules/command_center.py
from src.core.view_manager import ViewManager
from src.utils.config_loader import load_config
from src.utils.logger import setup_logger

logger = setup_logger("CommandCenter")

class CommandCenterModule:
    def __init__(self, view_manager: ViewManager, table_id: str, status_field_id: str):
        self.vm = view_manager
        self.table_id = table_id
        self.status_field_id = status_field_id
        self.config = load_config("command_center_config")

    def deploy(self):
        """
        Provisions the Kanban source view.
        """
        logger.info("Deploying Command Center Module...")
        
        view_name = "System_Interface_Source: Kanban"
        
        # 1. Create/Get View
        view_id = self.vm.ensure_view_exists(
            self.table_id,
            view_name,
            view_type="kanban" # Note: API creation of Kanban type depends on specific API version capabilities
        )

        # 2. Configure Grouping (Crucial for Kanban)
        # The Kanban board MUST know which field to stack cards by.
        self.vm.configure_kanban_view(
            view_id=view_id,
            table_id=self.table_id,
            grouping_field_id=self.status_field_id
        )

        logger.info(f"Command Center backed by view {view_id}, grouped by {self.status_field_id}")
        return view_id