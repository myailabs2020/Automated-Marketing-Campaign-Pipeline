import logging
from typing import List, Dict
from src.config.settings import Settings
from src.infrastructure.http_client import AsyncResilientClient
from src.domain.field_types import AirtableField

logger = logging.getLogger(__name__)

class AirtableSchemaManager:
    def __init__(self, client: AsyncResilientClient, base_id: str):
        self.client = client
        self.base_url = f"https://api.airtable.com/v0/meta/bases/{base_id}/tables"

    async def get_table_schema(self, table_id: str) -> List[str]:
        """Returns a list of field names that already exist in the table."""
        url = f"{self.base_url}" # Metadata endpoint usually lists all tables+fields
        # Note: Airtable Metadata API returns all tables in the base URL
        try:
            response = await self.client.request("GET", url)
            tables = response.json().get('tables', [])
            for t in tables:
                if t['id'] == table_id:
                    return [f['name'] for f in t['fields']]
            return []
        except Exception:
            return []

    async def create_field(self, table_id: str, field: AirtableField):
        """Adds a single column to an existing table."""
        url = f"{self.base_url}/{table_id}/fields"
        
        # Convert Pydantic model to dict, exclude None
        payload = field.model_dump(exclude_none=True)
        
        try:
            logger.info(f"   ➕ Adding missing field '{field.name}'...")
            await self.client.request("POST", url, json=payload)
        except Exception as e:
            logger.error(f"   ❌ Failed to add field {field.name}: {e}")
            # Non-blocking: continue to next field

    async def create_table(self, name: str, fields: List[AirtableField], description: str = "") -> str:
        """
        Smart Creation:
        1. If missing -> Create Table with all fields.
        2. If exists -> Check for missing fields and add them (Evolution).
        """
        
        # 1. Check if table exists
        response = await self.client.request("GET", self.base_url)
        existing_tables = {t['name']: t['id'] for t in response.json().get('tables', [])}

        # Convert Pydantic objects to dicts for API
        fields_payload = [f.model_dump(exclude_none=True) for f in fields]

        if name in existing_tables:
            table_id = existing_tables[name]
            logger.info(f"⚡ Table '{name}' exists. Checking schema drift...")
            
            # 2. DIFF LOGIC
            existing_field_names = self.get_table_schema(table_id)
            for field_obj in fields:
                if field_obj.name not in existing_field_names:
                    self.create_field(table_id, field_obj)
            
            return table_id

        # 3. Create New
        payload = {
            "name": name,
            "fields": fields_payload,
            "description": description
        }

        try:
            logger.info(f"🛠  Provisioning New Table: {name}...")
            response = self.client.request("POST", self.base_url, json=payload)
            return response.json().get('id')
        except Exception as e:
            logger.error(f"❌ Critical Failure creating '{name}': {str(e)}")
            raise