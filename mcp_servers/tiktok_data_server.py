"""
TikTok Data MCP Server
======================
Parse TikTok exported JSON data and extract video URLs from direct messages.

Tools:
- load_tiktok_data: Load and parse the exported JSON file
- list_conversations: List all DM conversations
- get_messages_by_sender: Filter messages by a specific sender
- extract_video_urls: Extract all video URLs from messages
- filter_messages_by_date: Filter messages within a date range
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Optional

from fastmcp import FastMCP
from pydantic import BaseModel

# Initialize MCP server
mcp = FastMCP("TikTokDataServer")

# In-memory store for loaded data
_loaded_data: dict = {}


class TikTokMessage(BaseModel):
    """Schema for a single TikTok DM message."""
    date: str
    sender: str
    content: str
    conversation: str


@mcp.tool()
async def load_tiktok_data(file_path: str) -> str:
    """Load and parse TikTok exported JSON data file.
    
    Args:
        file_path: Path to the TikTok exported JSON file (user_data.json)
    
    Returns:
        Summary of loaded data including number of conversations and messages.
    """
    global _loaded_data
    
    path = Path(file_path)
    if not path.exists():
        return f"❌ File not found: {file_path}"
    
    with open(path, "r", encoding="utf-8") as f:
        _loaded_data = json.load(f)
    
    # Count conversations and messages
    dm_section = _loaded_data.get("Direct Messages", {})
    chat_history = dm_section.get("Chat History", {})
    
    total_messages = 0
    conversations = []
    for conv_name, messages in chat_history.items():
        conversations.append(conv_name)
        total_messages += len(messages) if isinstance(messages, list) else 0
    
    return (
        f"✅ Data loaded successfully!\n"
        f"📂 File: {file_path}\n"
        f"💬 Conversations: {len(conversations)}\n"
        f"📨 Total messages: {total_messages}\n"
        f"📋 Conversations:\n" + "\n".join(f"  - {c}" for c in conversations)
    )


@mcp.tool()
async def list_conversations() -> str:
    """List all DM conversations found in the loaded TikTok data.
    
    Returns:
        List of conversation names with message counts.
    """
    if not _loaded_data:
        return "❌ No data loaded. Please use load_tiktok_data first."
    
    chat_history = _loaded_data.get("Direct Messages", {}).get("Chat History", {})
    
    if not chat_history:
        return "❌ No conversations found in the data."
    
    lines = ["📋 Conversations:"]
    for conv_name, messages in chat_history.items():
        count = len(messages) if isinstance(messages, list) else 0
        lines.append(f"  - {conv_name} ({count} messages)")
    
    return "\n".join(lines)


@mcp.tool()
async def get_messages_by_sender(sender_name: str) -> str:
    """Filter and return messages from a specific sender across all conversations.
    
    Args:
        sender_name: The username/name of the sender to filter by.
    
    Returns:
        JSON list of messages from the specified sender.
    """
    if not _loaded_data:
        return "❌ No data loaded. Please use load_tiktok_data first."
    
    chat_history = _loaded_data.get("Direct Messages", {}).get("Chat History", {})
    
    filtered_messages = []
    for conv_name, messages in chat_history.items():
        if not isinstance(messages, list):
            continue
        for msg in messages:
            if msg.get("From", "").lower() == sender_name.lower():
                filtered_messages.append({
                    "date": msg.get("Date", ""),
                    "sender": msg.get("From", ""),
                    "content": msg.get("Content", ""),
                    "conversation": conv_name,
                })
    
    if not filtered_messages:
        return f"❌ No messages found from sender: {sender_name}"
    
    return json.dumps(filtered_messages, ensure_ascii=False, indent=2)


@mcp.tool()
async def extract_video_urls(sender_name: Optional[str] = None) -> str:
    """Extract all TikTok video URLs from DM messages.
    
    Args:
        sender_name: Optional. Filter URLs from a specific sender only.
    
    Returns:
        JSON list of video URLs with metadata (date, sender, conversation).
    """
    if not _loaded_data:
        return "❌ No data loaded. Please use load_tiktok_data first."
    
    chat_history = _loaded_data.get("Direct Messages", {}).get("Chat History", {})
    
    video_urls = []
    tiktok_url_patterns = ["tiktok.com", "vm.tiktok.com", "vt.tiktok.com"]
    
    for conv_name, messages in chat_history.items():
        if not isinstance(messages, list):
            continue
        for msg in messages:
            # Filter by sender if specified
            if sender_name and msg.get("From", "").lower() != sender_name.lower():
                continue
            
            content = msg.get("Content", "")
            
            # Check if content contains a TikTok video URL
            if any(pattern in content for pattern in tiktok_url_patterns):
                video_urls.append({
                    "url": content.strip(),
                    "date": msg.get("Date", ""),
                    "sender": msg.get("From", ""),
                    "conversation": conv_name,
                })
    
    if not video_urls:
        return "❌ No video URLs found in messages."
    
    return json.dumps(video_urls, ensure_ascii=False, indent=2)


@mcp.tool()
async def filter_messages_by_date(
    start_date: str,
    end_date: str,
    sender_name: Optional[str] = None,
) -> str:
    """Filter messages within a specific date range.
    
    Args:
        start_date: Start date in format 'YYYY-MM-DD'
        end_date: End date in format 'YYYY-MM-DD'
        sender_name: Optional. Filter by specific sender.
    
    Returns:
        JSON list of filtered messages.
    """
    if not _loaded_data:
        return "❌ No data loaded. Please use load_tiktok_data first."
    
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        return "❌ Invalid date format. Use 'YYYY-MM-DD'."
    
    chat_history = _loaded_data.get("Direct Messages", {}).get("Chat History", {})
    
    filtered = []
    for conv_name, messages in chat_history.items():
        if not isinstance(messages, list):
            continue
        for msg in messages:
            if sender_name and msg.get("From", "").lower() != sender_name.lower():
                continue
            
            try:
                msg_date = datetime.strptime(
                    msg.get("Date", "")[:10], "%Y-%m-%d"
                )
                if start <= msg_date <= end:
                    filtered.append({
                        "date": msg.get("Date", ""),
                        "sender": msg.get("From", ""),
                        "content": msg.get("Content", ""),
                        "conversation": conv_name,
                    })
            except (ValueError, TypeError):
                continue
    
    if not filtered:
        return f"❌ No messages found between {start_date} and {end_date}."
    
    return json.dumps(filtered, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
