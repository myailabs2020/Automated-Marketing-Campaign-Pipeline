import sys
from pydantic_settings import BaseSettings
from pydantic import Field, ValidationError
from dotenv import load_dotenv

# Load .env explicitly
load_dotenv()

class AppSettings(BaseSettings):
    airtable_api_key: str = Field(..., description="Airtable Personal Access Token")
    base_id: str = Field(..., pattern=r"^app[a-zA-Z0-9]+$", description="Airtable Base ID (starts with app)")
    environment: str = Field("dev", description="dev, staging, or prod")
    log_level: str = Field("INFO", description="Logging verbosity")
    internal_api_key: str = Field(..., description="Secret key for Airtable Webhooks to authenticate")
    
    class Config:
        env_file = ".env"
        case_sensitive = False

try:
    Settings = AppSettings()
except ValidationError as e:
    print("❌ FATAL CONFIGURATION ERROR: Missing or Invalid Environment Variables")
    print(e.json())
    sys.exit(1)