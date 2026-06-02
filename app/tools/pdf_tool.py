"""
PDF Export Tool: Converts HTML/Markdown research reports into styled PDFs using WeasyPrint.
"""
import os
from pathlib import Path
from datetime import datetime

from app.utils.markdown import to_html, wrap_in_document
from app.utils.logging import setup_logger

logger = setup_logger("pdf_tool")

EXPORTS_DIR = Path("assets/exports/pdf")


def export_report_to_pdf(
    title: str,
    markdown_content: str,
    trace_id: str,
) -> str:
    """
    Convert a markdown report to a styled PDF file.
    Returns the relative path for Reflex to download from the assets folder.
    """
    try:
        from weasyprint import HTML, CSS
    except ImportError:
        logger.error("[PDFTool] WeasyPrint is not installed. Run: pip install weasyprint")
        raise

    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"report_{trace_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    output_path = EXPORTS_DIR / filename

    # Convert markdown to styled HTML
    html_body = to_html(markdown_content)
    full_html = wrap_in_document(title, html_body)

    # Additional PDF-specific CSS
    pdf_css = CSS(string="""
        @page {
            margin: 2cm;
            @bottom-right { content: "Page " counter(page) " of " counter(pages); font-size: 9pt; color: #666; }
            @top-center { content: string(title); font-size: 9pt; color: #666; }
        }
        h1 { string-set: title content(); }
        body { font-size: 11pt; }
        a { color: #0f3460; }
        pre { font-size: 9pt; }
    """)

    logger.info(f"[PDFTool] Generating PDF: {output_path}")
    HTML(string=full_html).write_pdf(str(output_path), stylesheets=[pdf_css])
    logger.info(f"[PDFTool] PDF saved: {output_path}")
    return f"exports/pdf/{filename}"
