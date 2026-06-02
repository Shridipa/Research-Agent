"""
Markdown Report Generator: Saves research reports as .md files.
"""
from pathlib import Path
from datetime import datetime

from app.utils.logging import setup_logger

logger = setup_logger("markdown_generator")

EXPORTS_DIR = Path("assets/exports/markdown")


def save_markdown_report(title: str, content: str, trace_id: str) -> str:
    """
    Save a markdown research report to disk.
    Returns the relative path for Reflex to download from the assets folder.
    """
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() or c in "-_ " else "_" for c in title)[:50]
    filename = f"{safe_title}_{trace_id[:8]}_{timestamp}.md"
    output_path = EXPORTS_DIR / filename

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    logger.info(f"[MarkdownExport] Saved: {output_path}")
    return f"exports/markdown/{filename}"
