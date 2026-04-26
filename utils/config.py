"""
Configuration Management
========================
Load environment variables and provide typed config access.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Config:
    """Application configuration from environment variables."""

    # LLM (Ollama)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_VISION_MODEL: str = os.getenv("OLLAMA_VISION_MODEL", "llama3.2-vision:11b")
    OLLAMA_TEXT_MODEL: str = os.getenv("OLLAMA_TEXT_MODEL", "llama3.2:8b")

    # Google Sheets
    GOOGLE_CREDENTIALS_PATH: str = os.getenv(
        "GOOGLE_CREDENTIALS_PATH", "./credentials/service_account.json"
    )

    # TikTok
    TIKTOK_DATA_PATH: str = os.getenv("TIKTOK_DATA_PATH", "./data/user_data.json")
    TIKTOK_COOKIES_PATH: str = os.getenv(
        "TIKTOK_COOKIES_PATH", "./data/tiktok_cookies.json"
    )

    # Web UI
    WEB_HOST: str = os.getenv("WEB_HOST", "0.0.0.0")
    WEB_PORT: int = int(os.getenv("WEB_PORT", "8000"))

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Paths
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    DATA_DIR: Path = PROJECT_ROOT / "data"
    CREDENTIALS_DIR: Path = PROJECT_ROOT / "credentials"


config = Config()
