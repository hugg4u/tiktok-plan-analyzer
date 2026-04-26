"""
Run Agent
=========
Main entry point for the TikTok video analyzer AI agent.

Usage:
    python scripts/run_agent.py --data ./data/user_data.json --sheet "TikTok Analysis"
"""

import argparse
from rich.console import Console

console = Console()


def main():
    parser = argparse.ArgumentParser(
        description="TikTok Video Analyzer AI Agent"
    )
    parser.add_argument(
        "--data",
        default="./data/user_data.json",
        help="Path to TikTok exported JSON data file",
    )
    parser.add_argument(
        "--sheet",
        default="TikTok Video Analysis",
        help="Google Sheets spreadsheet name",
    )
    parser.add_argument(
        "--sender",
        default=None,
        help="Filter messages from specific sender (optional)",
    )
    args = parser.parse_args()
    
    console.print("\n[bold cyan]🎬 TikTok Video Analyzer[/bold cyan]")
    console.print("=" * 50)
    console.print(f"📂 Data file: {args.data}")
    console.print(f"📊 Target sheet: {args.sheet}")
    if args.sender:
        console.print(f"👤 Filter sender: {args.sender}")
    console.print("=" * 50)
    
    # TODO: Initialize MCP clients and run agent
    # Will be implemented after choosing LLM backend
    console.print(
        "\n[yellow]⚠️  Agent graph not yet implemented.[/yellow]"
        "\n[dim]Awaiting LLM backend selection and MCP transport configuration.[/dim]"
    )


if __name__ == "__main__":
    main()
