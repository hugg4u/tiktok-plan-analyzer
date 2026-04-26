"""
Agent State Schema
==================
State that flows through the LangGraph travel analyzer agent.
"""

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the TikTok Travel Planner agent."""

    # Chat conversation
    messages: Annotated[list, add_messages]

    # Current processing context
    video_urls: list[str]
    current_video_url: Optional[str]
    video_metadata: Optional[dict]
    video_comments: Optional[dict]
    search_results: Optional[list]
    analysis_result: Optional[dict]

    # Google Sheets target
    target_spreadsheet: Optional[str]
    target_sheet: Optional[str]
    sheet_headers: Optional[list]

    # Status tracking
    processed_count: int
    error_count: int
    errors: list[str]
