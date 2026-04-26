"""Pydantic models for video metadata."""

from pydantic import BaseModel
from typing import Optional


class VideoInfo(BaseModel):
    """Metadata extracted from a TikTok video."""
    url: str
    title: str = "N/A"
    description: str = "N/A"
    uploader: str = "N/A"
    uploader_id: str = "N/A"
    view_count: int = 0
    like_count: int = 0
    comment_count: int = 0
    repost_count: int = 0
    duration: int = 0
    upload_date: str = "N/A"
    thumbnail: str = ""
    tags: list[str] = []
    track: str = "N/A"
    artist: str = "N/A"
    status: str = "success"
    error: Optional[str] = None


class VideoAnalysis(BaseModel):
    """AI-generated analysis of a video."""
    title: str
    creator: str
    creator_id: str
    duration: str
    views: str
    likes: str
    comments: str
    engagement_rate: str
    engagement_level: str
    hashtags: list[str] = []
    music: str = "N/A"
    upload_date: str = "N/A"
    thumbnail: str = ""
    url: str = ""
    ai_summary: str = ""
