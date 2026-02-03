import logging
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# Enterprise Logging
logger = logging.getLogger(__name__)

class AirtableError(Exception):
    """Base exception for Airtable interactions."""
    pass

class ResourceNotFoundError(AirtableError):
    """Raised when a View or Table is missing."""
    pass

class AirtableClient:
    def __init__(self, api_key: str, base_id: str):
        self.base_url = f"https://api.airtable.com/v0/meta/bases/{base_id}"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Enterprise Grade: Connection Pooling & Retries at Socket Level
        self.session = requests.Session()
        retries = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
        self.session.mount('https://', HTTPAdapter(max_retries=retries))

    # Enterprise Grade: Decorator-based Retry Logic for API Rate Limits (429)
    @retry(
        stop=stop_after_attempt(5), 
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(requests.exceptions.ConnectionError)
    )
    def _request(self, method: str, endpoint: str, payload: dict = None):
        url = f"{self.base_url}/{endpoint}"
        try:
            response = self.session.request(
                method, 
                url, 
                headers=self.headers, 
                json=payload
            )
            
            # Specific Error Handling
            if response.status_code == 429:
                logger.warning("Rate limit hit. Tenacity will retry...")
                raise requests.exceptions.ConnectionError("Rate Limit")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                raise ResourceNotFoundError(f"Resource not found: {url}")
            logger.error(f"HTTP Error {e.response.status_code}: {e.response.text}")
            raise AirtableError(f"API Request Failed: {str(e)}")

    def list_views(self, table_id: str):
        return self._request("GET", f"tables/{table_id}/views")

    def create_view(self, table_id: str, view_config: dict):
        logger.info(f"Creating view '{view_config.get('name')}'...")
        return self._request("POST", f"tables/{table_id}/views", view_config)

    def update_view_configuration(self, view_id: str, table_id: str, config: dict):
        logger.info(f"Patching view {view_id}...")
        return self._request("PATCH", f"tables/{table_id}/views/{view_id}", config)