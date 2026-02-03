import asyncio
import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich.json import JSON

# Add project root to path
sys.path.append(os.getcwd())

# Import Components
from src.intelligence.core.validator import PromptValidator

# Import Definitions
from src.intelligence.definitions.strategy import StrategyPrompt, StrategyOutput
from src.intelligence.definitions.social import SocialPrompt, SocialOutput
from src.intelligence.definitions.influencer import InfluencerPrompt, InfluencerKitOutput

console = Console()

async def run_live_tests():
    console.print("[bold blue]🧠 Starting Live Intelligence Testbed[/bold blue]")
    
    # Check API Key
    if not os.getenv("OPENAI_API_KEY"):
        console.print("[bold red]❌ Error: OPENAI_API_KEY not found in env.[/bold red]")
        return

    validator = PromptValidator()

    # --- TEST 1: STRATEGY GENERATOR ---
    mock_strategy_input = """
    Brand: 'EcoWare' (Sustainable Tupperware).
    Voice: Witty, Conscious, Gen-Z friendly.
    Goal: Drive 500 pre-orders for new Bento Box.
    Timeline: 4 Weeks.
    """
    
    console.print(Panel("Testing Strategy Generator...", style="cyan"))
    result = await validator.test_prompt(StrategyPrompt, StrategyOutput, mock_strategy_input)
    
    if result["success"]:
        console.print("[green]✅ Strategy JSON Validated![/green]")
        # Print first weekly theme as proof
        week1 = result['data']['weekly_plan'][0]
        console.print(f"   [bold]Week 1 Theme:[/bold] {week1['theme_title']}")
        console.print(f"   [bold]Hook:[/bold] {week1['hook_concepts'][0]}")
    else:
        console.print(f"[red]❌ Strategy Failed:[/red] {result['error']}")

    # --- TEST 2: SOCIAL GENERATOR ---
    mock_social_input = """
    Platform: LinkedIn.
    Theme: "Stop using plastic for lunch".
    Angle: "Cost savings of bringing lunch".
    Brand Voice: Professional but urgent.
    """
    
    console.print(Panel("\nTesting Social Generator...", style="magenta"))
    result = await validator.test_prompt(SocialPrompt, SocialOutput, mock_social_input)
    
    if result["success"]:
        console.print("[green]✅ Social JSON Validated![/green]")
        post = result['data']['posts'][0]
        console.print(f"   [bold]Headline:[/bold] {post['hook_headline']}")
        console.print(f"   [bold]CTA:[/bold] {post['call_to_action']}")
    else:
        console.print(f"[red]❌ Social Failed:[/red] {result['error']}")

    # --- TEST 3: INFLUENCER KIT ---
    mock_inf_input = """
    Product: EcoWare Bento Box ($45).
    Target: Mommy Bloggers & Fitness Influencers.
    Offer: Free product + 15% affiliate code.
    """
    
    console.print(Panel("\nTesting Influencer Generator...", style="yellow"))
    result = await validator.test_prompt(InfluencerPrompt, InfluencerKitOutput, mock_inf_input)
    
    if result["success"]:
        console.print("[green]✅ Influencer JSON Validated![/green]")
        email = result['data']['outreach_sequence'][0]
        console.print(f"   [bold]Subject:[/bold] {email['subject_line']}")
    else:
        console.print(f"[red]❌ Influencer Failed:[/red] {result['error']}")

if __name__ == "__main__":
    asyncio.run(run_live_tests())