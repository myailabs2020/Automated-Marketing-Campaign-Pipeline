from functools import lru_cache
from src.infrastructure.airtable.client import AsyncResilientClient # Or ResilientClient
from src.config.settings import Settings

# Singleton instance holder
_airtable_client_instance = None

def get_airtable_client() -> AsyncResilientClient:
    """
    Returns a Global Singleton of the Airtable Client.
    Ensures all workflows share the same Rate Limiting Semaphore.
    """
    global _airtable_client_instance
    
    if _airtable_client_instance is None:
        # Initialize with global API key
        _airtable_client_instance = AsyncResilientClient(Settings.airtable_api_key)
    
    return _airtable_client_instance