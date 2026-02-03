from fastapi import FastAPI
from src.orchestration.api.routes import router
from src.orchestration.api.middleware import EnterpriseMiddleware
from src.config.logging import setup_logging

setup_logging()

app = FastAPI(
    title="Marketing AI Platform Orchestrator",
    version="1.0.0",
    docs_url="/docs" # Disable in prod if needed
)

# Apply Middleware
app.add_middleware(EnterpriseMiddleware)

# Include Routes
app.include_router(router)

@app.get("/health")
def health_check():
    return {"status": "healthy"}