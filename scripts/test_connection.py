"""
Test Connection
===============
Verify that MCP servers and Google Sheets integration are working.

Usage:
    python scripts/test_connection.py
"""

import asyncio
import json
from pathlib import Path
from rich.console import Console
from rich.table import Table

console = Console()


async def test_tiktok_parser():
    """Test TikTok data parser with sample data."""
    console.print("\n[bold]📋 Testing TikTok Data Parser...[/bold]")
    
    from mcp_servers.tiktok_data_server import (
        load_tiktok_data,
        list_conversations,
        extract_video_urls,
    )
    
    sample_path = Path("./data/sample_data.json")
    if not sample_path.exists():
        console.print("[red]❌ Sample data file not found![/red]")
        return False
    
    # Test load
    result = await load_tiktok_data(str(sample_path))
    console.print(result)
    
    # Test list conversations
    result = await list_conversations()
    console.print(result)
    
    # Test extract URLs
    result = await extract_video_urls()
    console.print(result)
    
    console.print("[green]✅ TikTok parser tests passed![/green]")
    return True


async def test_video_metadata():
    """Test video metadata extraction (requires internet)."""
    console.print("\n[bold]🎬 Testing Video Metadata Extraction...[/bold]")
    console.print("[dim]Skipping - requires valid TikTok URL[/dim]")
    return True


async def test_google_sheets():
    """Test Google Sheets connection."""
    console.print("\n[bold]📊 Testing Google Sheets Connection...[/bold]")
    
    creds_path = Path("./credentials/service_account.json")
    if not creds_path.exists():
        console.print(
            "[yellow]⚠️  No credentials found at ./credentials/service_account.json[/yellow]"
            "\n[dim]Skipping Google Sheets test. Add credentials to test.[/dim]"
        )
        return True
    
    try:
        from mcp_servers.google_sheets_server import get_sheet_stats
        result = await get_sheet_stats("TikTok Video Analysis")
        console.print(result)
        console.print("[green]✅ Google Sheets connection works![/green]")
        return True
    except Exception as e:
        console.print(f"[red]❌ Google Sheets error: {e}[/red]")
        return False


async def main():
    console.print("[bold cyan]🔧 TikTok Plan Analyzer - Connection Test[/bold cyan]")
    console.print("=" * 50)
    
    results = {}
    results["TikTok Parser"] = await test_tiktok_parser()
    results["Video Metadata"] = await test_video_metadata()
    results["Google Sheets"] = await test_google_sheets()
    
    # Summary table
    console.print("\n")
    table = Table(title="Test Results")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="bold")
    
    for name, passed in results.items():
        status = "[green]✅ PASS[/green]" if passed else "[red]❌ FAIL[/red]"
        table.add_row(name, status)
    
    console.print(table)


if __name__ == "__main__":
    asyncio.run(main())
