import time
import uuid
import logging
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from src.config.settings import Settings

logger = logging.getLogger("API")

class EnterpriseMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 1. Tracing: Generate Correlation ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Add to Logger Context (Simplified for standard logging)
        # In a real setup, we'd use structlog contextvars
        start_time = time.time()
        
        # 2. Security: Validate API Key
        # Skip auth for docs or health checks
        if "/docs" not in request.url.path and "/openapi.json" not in request.url.path:
            client_key = request.headers.get("X-API-Key")
            # Query param fallback for simple scripts
            if not client_key:
                client_key = request.query_params.get("api_key")
                
            if client_key != Settings.internal_api_key:
                logger.warning(f"⛔ Unauthorized access attempt. ID: {request_id}")
                return await self._error_response(401, "Invalid API Key")

        # 3. Process Request
        try:
            response = await call_next(request)
            
            # 4. Observability: Add execution time header
            process_time = (time.time() - start_time) * 1000
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
            
            return response
            
        except Exception as e:
            logger.error(f"💥 Unhandled Exception ID {request_id}: {str(e)}")
            return await self._error_response(500, "Internal Server Error")

    async def _error_response(self, status_code, message):
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=status_code, content={"error": message})