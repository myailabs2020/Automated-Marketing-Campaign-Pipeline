import requests
import logging
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from requests.exceptions import RequestException, HTTPError

logger = logging.getLogger("AsyncClient")

class AsyncResilientClient:
    """
    Enterprise HTTP Client wrapper with automatic retries for
    transient failures and rate limits.
    """
    def __init__(self, api_key: str):
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })


    def validate_scopes(self):
        """
        Checks if the provided token has the required scopes.
        """
        try:
            # The 'whoami' endpoint returns token details
            response = self.request("GET", "https://api.airtable.com/v0/meta/whoami")
            data = response.json()
            
            scopes = data.get('scopes', [])
            required = ['schema.bases:write', 'data.records:write']
            
            missing = [req for req in required if req not in scopes]
            
            if missing:
                raise PermissionError(
                    f"⛔ CRITICAL: API Token missing scopes: {missing}. "
                    f"Current scopes: {scopes}"
                )
            
            logger.info("🔐 Token scopes verified successfully.")
            return True
            
        except Exception as e:
            logger.error(f"Token validation failed: {e}")
            raise

    def _is_retryable_error(exception):
        """Define what constitutes a temporary failure."""
        if isinstance(exception, HTTPError):
            # Retry on 429 (Rate Limit) and 5xx (Server Error)
            return exception.response.status_code == 429 or 500 <= exception.response.status_code < 600
        return isinstance(exception, RequestException)

    @retry(
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    async def request(self, method: str, url: str, **kwargs):
        async with self.semaphore:
            response = await self.client.request(method, url, **kwargs)
            
            if response.status_code == 429:
                logger.warning("⚠️ Rate Limit 429 Hit. Tenacity will retry.")
                # Force a raise to trigger retry logic
                response.raise_for_status()
                
            response.raise_for_status()
            return response