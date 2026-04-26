"""
Run MCP Servers
===============
Start all three MCP servers for the TikTok analyzer.

Usage:
    python scripts/run_mcp_servers.py [--server tiktok|video|sheets|all]
"""

import sys
import argparse


def main():
    parser = argparse.ArgumentParser(description="Run TikTok Analyzer MCP Servers")
    parser.add_argument(
        "--server",
        choices=["tiktok", "video", "sheets", "all"],
        default="all",
        help="Which server to run (default: all)",
    )
    args = parser.parse_args()
    
    if args.server in ("tiktok", "all"):
        print("🚀 Starting TikTok Data MCP Server...")
        from mcp_servers.tiktok_data_server import mcp as tiktok_mcp
        tiktok_mcp.run()
    
    elif args.server == "video":
        print("🚀 Starting Video Analysis MCP Server...")
        from mcp_servers.video_analysis_server import mcp as video_mcp
        video_mcp.run()
    
    elif args.server == "sheets":
        print("🚀 Starting Google Sheets MCP Server...")
        from mcp_servers.google_sheets_server import mcp as sheets_mcp
        sheets_mcp.run()


if __name__ == "__main__":
    main()
