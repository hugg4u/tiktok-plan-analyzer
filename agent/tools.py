"""
Agent Tools
============
Convert MCP server functions into LangChain tools for the agent.
"""

from langchain_core.tools import tool

# ============================================================
# MCP #1: TikTok Data Parser Tools
# ============================================================
from mcp_servers.tiktok_data_server import (
    load_tiktok_data as _load_tiktok_data,
    list_conversations as _list_conversations,
    get_messages_by_sender as _get_messages_by_sender,
    extract_video_urls as _extract_video_urls,
    filter_messages_by_date as _filter_messages_by_date,
)


@tool
async def load_tiktok_data(file_path: str) -> str:
    """Load and parse TikTok exported JSON data file."""
    return await _load_tiktok_data(file_path)


@tool
async def list_conversations() -> str:
    """List all DM conversations in loaded TikTok data."""
    return await _list_conversations()


@tool
async def get_messages_by_sender(sender_name: str) -> str:
    """Get messages from a specific sender across all conversations."""
    return await _get_messages_by_sender(sender_name)


@tool
async def extract_video_urls(sender_name: str = "") -> str:
    """Extract TikTok video URLs from DM messages. Optionally filter by sender."""
    return await _extract_video_urls(sender_name or None)


@tool
async def filter_messages_by_date(start_date: str, end_date: str, sender_name: str = "") -> str:
    """Filter messages by date range (YYYY-MM-DD format)."""
    return await _filter_messages_by_date(start_date, end_date, sender_name or None)


# ============================================================
# MCP #2: Video Analysis Tools
# ============================================================
from mcp_servers.video_analysis_server import (
    get_video_metadata as _get_video_metadata,
    batch_get_metadata as _batch_get_metadata,
    analyze_images as _analyze_images,
    summarize_video_content as _summarize_video_content,
    analyze_video_content as _analyze_video_content,
)


@tool
async def get_video_metadata(video_url: str) -> str:
    """Extract metadata from a TikTok video (title, views, likes, duration, hashtags, music)."""
    return await _get_video_metadata(video_url)


@tool
async def batch_get_metadata(video_urls_json: str) -> str:
    """Extract metadata for multiple TikTok videos. Input: JSON array of URLs."""
    return await _batch_get_metadata(video_urls_json)


@tool
async def analyze_images(image_urls_json: str, context: str = "") -> str:
    """Analyze slideshow images using AI vision. Input: JSON array of image URLs."""
    return await _analyze_images(image_urls_json, context)


@tool
async def summarize_video_content(
    metadata_json: str,
    comments_json: str = "[]",
    search_results_json: str = "[]",
) -> str:
    """Generate comprehensive travel-focused summary combining metadata, comments, and web info."""
    return await _summarize_video_content(metadata_json, comments_json, search_results_json)


@tool
async def analyze_video_content(video_metadata_json: str) -> str:
    """Analyze engagement metrics (views, likes, engagement rate) of a video."""
    return await _analyze_video_content(video_metadata_json)


# ============================================================
# MCP #3: Google Sheets Tools
# ============================================================
from mcp_servers.google_sheets_server import (
    list_spreadsheets as _list_spreadsheets,
    read_sheet_structure as _read_sheet_structure,
    create_or_open_spreadsheet as _create_or_open_spreadsheet,
    read_sheet as _read_sheet,
    append_rows as _append_rows,
    update_row as _update_row,
    get_sheet_stats as _get_sheet_stats,
)


@tool
async def list_spreadsheets() -> str:
    """List all Google Spreadsheets accessible by the service account."""
    return await _list_spreadsheets()


@tool
async def read_sheet_structure(spreadsheet_name: str, sheet_name: str = "") -> str:
    """Read column headers and tabs from a spreadsheet to understand its structure."""
    return await _read_sheet_structure(spreadsheet_name, sheet_name or None)


@tool
async def create_or_open_spreadsheet(
    spreadsheet_name: str,
    sheet_name: str = "Sheet1",
    headers_json: str = "[]",
) -> str:
    """Create new or open existing spreadsheet. Optionally set headers."""
    return await _create_or_open_spreadsheet(spreadsheet_name, sheet_name, headers_json)


@tool
async def read_sheet(spreadsheet_name: str, sheet_name: str = "Sheet1") -> str:
    """Read all data from a Google Sheet worksheet."""
    return await _read_sheet(spreadsheet_name, sheet_name)


@tool
async def append_rows(spreadsheet_name: str, rows_json: str, sheet_name: str = "Sheet1") -> str:
    """Append data rows to Google Sheet. Keys in row objects should match column headers."""
    return await _append_rows(spreadsheet_name, rows_json, sheet_name)


@tool
async def update_row(
    spreadsheet_name: str,
    row_number: int,
    updates_json: str,
    sheet_name: str = "Sheet1",
) -> str:
    """Update specific cells in a row. updates_json maps column names to new values."""
    return await _update_row(spreadsheet_name, row_number, updates_json, sheet_name)


@tool
async def get_sheet_stats(spreadsheet_name: str, sheet_name: str = "Sheet1") -> str:
    """Get statistics about a Google Sheet (row count, headers, last entry)."""
    return await _get_sheet_stats(spreadsheet_name, sheet_name)


# ============================================================
# MCP #4: Web Search Tools
# ============================================================
from mcp_servers.web_search_server import (
    search_destination as _search_destination,
    search_place as _search_place,
    search_general as _search_general,
)


@tool
async def search_destination(destination: str) -> str:
    """Search for travel destination info, reviews, tips, and warnings."""
    return await _search_destination(destination)


@tool
async def search_place(place_name: str, location: str = "") -> str:
    """Search for a specific restaurant, cafe, or attraction with reviews."""
    return await _search_place(place_name, location)


@tool
async def search_general(query: str) -> str:
    """Perform a general web search."""
    return await _search_general(query)


# ============================================================
# MCP #5: Playwright Browser Tools
# ============================================================
from mcp_servers.playwright_server import (
    login_tiktok as _login_tiktok,
    save_cookies as _save_cookies,
    scan_dm_messages as _scan_dm_messages,
    extract_top_comments as _extract_top_comments,
    close_browser as _close_browser,
)


@tool
async def login_tiktok() -> str:
    """Open TikTok login page in browser. Login manually then call save_cookies."""
    return await _login_tiktok()


@tool
async def save_cookies() -> str:
    """Save browser cookies after TikTok login for future sessions."""
    return await _save_cookies()


@tool
async def scan_dm_messages(contact_name: str, keyword: str, max_scroll: int = 10) -> str:
    """Scan TikTok DMs with a contact to find video links related to a keyword/destination."""
    return await _scan_dm_messages(contact_name, keyword, max_scroll)


@tool
async def extract_top_comments(video_url: str, limit: int = 30) -> str:
    """Extract top comments from a TikTok video page."""
    return await _extract_top_comments(video_url, limit)


@tool
async def close_browser() -> str:
    """Close the Playwright browser instance."""
    return await _close_browser()


# ============================================================
# Collect all tools
# ============================================================

def get_all_tools():
    """Return list of all available LangChain tools."""
    return [
        # TikTok Data
        load_tiktok_data,
        list_conversations,
        get_messages_by_sender,
        extract_video_urls,
        filter_messages_by_date,
        # Video Analysis
        get_video_metadata,
        batch_get_metadata,
        analyze_images,
        summarize_video_content,
        analyze_video_content,
        # Google Sheets
        list_spreadsheets,
        read_sheet_structure,
        create_or_open_spreadsheet,
        read_sheet,
        append_rows,
        update_row,
        get_sheet_stats,
        # Web Search
        search_destination,
        search_place,
        search_general,
        # Playwright
        login_tiktok,
        save_cookies,
        scan_dm_messages,
        extract_top_comments,
        close_browser,
    ]
