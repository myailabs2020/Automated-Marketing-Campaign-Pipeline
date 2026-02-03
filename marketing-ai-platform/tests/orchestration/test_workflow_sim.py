import asyncio
import logging
import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from rich.console import Console
from tests.orchestration.mocks import MockAirtableClient, MockLLMGateway, MOCK_CAMPAIGN_ID
from src.orchestration.workflows.strategy import StrategyWorkflow

# Setup Logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
console = Console()

async def run_simulation():
    console.print("[bold blue]🧪 Starting Orchestration Simulation[/bold blue]")

    # 1. Setup Environment (Inject Mocks)
    mock_db = MockAirtableClient()
    mock_ai = MockLLMGateway()
    
    # 2. Instantiate Workflow with Mocks
    workflow = StrategyWorkflow(client=mock_db, gateway=mock_ai)

    # 3. Execute
    try:
        console.print(f"▶️ Triggering Workflow for Campaign: [cyan]{MOCK_CAMPAIGN_ID}[/cyan]")
        result = await workflow.run(MOCK_CAMPAIGN_ID)
        
        console.print("\n[bold green]✅ Simulation Successful![/bold green]")
        console.print("Output Data:")
        console.print(result)
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Simulation Failed:[/bold red] {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_simulation())