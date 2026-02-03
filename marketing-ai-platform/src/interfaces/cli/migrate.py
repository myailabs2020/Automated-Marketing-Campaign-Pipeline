import asyncio
from src.config.settings import Settings
from src.infrastructure.http_client import AsyncResilientClient
from src.infrastructure.airtable.schema_manager import AirtableSchemaManager
from src.services.migration_service import MigrationService

async def run():
    # 1. Compose Dependencies (Composition Root)
    client = AsyncResilientClient(Settings.airtable_api_key)
    manager = AirtableSchemaManager(client, Settings.base_id)
    service = MigrationService(manager)

    try:
        await service.run_migration()
    finally:
        await client.close()

def main():
    asyncio.run(run())

if __name__ == '__main__':
    main()