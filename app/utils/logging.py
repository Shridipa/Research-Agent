"""
Structured logging utility with rich console output and file logging.
"""
import logging
import sys
from pathlib import Path
from rich.logging import RichHandler
from rich.console import Console

console = Console()

def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """Set up a logger with rich console and file handler."""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    if not logger.handlers:
        # Rich console handler
        rich_handler = RichHandler(console=console, rich_tracebacks=True, show_time=True, show_path=False)
        rich_handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(rich_handler)

        # File handler - logs directory
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        file_handler = logging.FileHandler(logs_dir / "research.log", encoding="utf-8")
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s | %(name)s | %(levelname)s | %(message)s")
        )
        logger.addHandler(file_handler)

    return logger

# Root logger for the app
root_logger = setup_logger("research_assistant")
