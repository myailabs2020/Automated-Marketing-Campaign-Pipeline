# src/utils/config_loader.py
import json
import os
from pathlib import Path
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

def load_config(module_name: str) -> dict:
    """
    Loads JSON configuration for a specific module from src/config/.
    """
    # Resolve path relative to this file
    base_path = Path(__file__).parent.parent / "config"
    file_path = base_path / f"{module_name}_config.json"
    
    try:
        with open(file_path, "r") as f:
            config = json.load(f)
            logger.info(f"Loaded configuration for {module_name}")
            return config
    except FileNotFoundError:
        logger.error(f"Configuration file missing: {file_path}")
        raise
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in: {file_path}")
        raise