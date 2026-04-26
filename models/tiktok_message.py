"""Pydantic models for TikTok message data."""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TikTokMessage(BaseModel):
    """A single message from TikTok DMs."""
    date: str
    sender: str
    content: str
    conversation: str


class VideoReference(BaseModel):
    """A video URL extracted from a TikTok DM."""
    url: str
    date_sent: str
    sender: str
    conversation: str
