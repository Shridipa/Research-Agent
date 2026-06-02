"""
PDF Report Generator: Convenience wrapper used by the orchestrator.
Delegates to the pdf_tool with extra cover-page metadata.
"""
from app.tools.pdf_tool import export_report_to_pdf

__all__ = ["export_report_to_pdf"]
