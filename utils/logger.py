"""
Logging Setup
=============
Configures rich logging for the application.
"""

import logging
from rich.logging import RichHandler
from utils.config import config


def setup_logger(name: str = "tiktok-analyzer") -> logging.Logger:
    """Create a configured logger with rich output.
    
    Args:
        name: Logger name.
    
    Returns:
        Configured logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))
    
    if not logger.handlers:
        handler = RichHandler(
            rich_tracebacks=True,
            markup=True,
            show_time=True,
            show_path=False,
        )
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    
    return logger


# Default logger
logger = setup_logger()
