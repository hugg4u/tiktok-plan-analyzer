"""Pydantic model for a Google Sheet row."""

from pydantic import BaseModel
from typing import Optional


class SheetRow(BaseModel):
    """A single row in the Google Sheets analysis output."""
    stt: int = 0
    date_sent: str = ""
    sender: str = ""
    video_url: str = ""
    title: str = ""
    creator: str = ""
    views: str = ""
    likes: str = ""
    comments: str = ""
    duration: str = ""
    engagement_rate: str = ""
    engagement_level: str = ""
    hashtags: str = ""
    music: str = ""
    upload_date: str = ""
    ai_summary: str = ""
    analyzed_at: str = ""
