"""
Orchestrator: Top-level entry point for running a research job.
Manages DB persistence, PDF export, and ties the full pipeline together.
"""
import asyncio
from pathlib import Path

from app.workflows.research_pipeline import ResearchPipeline
from app.services.storage_service import storage, init_db
from app.services.openai_service import gen_trace_id
from app.tools.pdf_tool import export_report_to_pdf
from app.exports.markdown.generator import save_markdown_report
from app.schemas.report import ResearchReport
from app.utils.logging import setup_logger

logger = setup_logger("orchestrator")


async def run_research(
    query: str,
    max_depth: int = 3,
    export_pdf: bool = True,
    log_callback=None,
) -> dict:
    """
    Top-level function to run a full research job.

    Args:
        query: The research question.
        max_depth: Maximum iterative research depth (1–5).
        export_pdf: If True, generate a PDF export.
        log_callback: Optional async callback for live log streaming.

    Returns:
        dict with keys: trace_id, report, markdown_path, pdf_path (if exported).
    """
    init_db()
    trace_id = gen_trace_id()
    logger.info(f"[Orchestrator] Starting research | trace={trace_id}")
    logger.info(f"[Orchestrator] Query: {query}")

    # Save initial session record
    storage.save_session(trace_id=trace_id, query=query, status="running")

    pipeline = ResearchPipeline(
        query=query,
        max_depth=max_depth,
        log_callback=log_callback,
    )

    try:
        report: ResearchReport = await pipeline.run()

        # Save markdown
        markdown_path = save_markdown_report(
            title=report.title,
            content=report.markdown_report,
            trace_id=trace_id,
        )

        # Save PDF
        pdf_path = None
        if export_pdf:
            try:
                pdf_path = export_report_to_pdf(
                    title=report.title,
                    markdown_content=report.markdown_report,
                    trace_id=trace_id,
                )
            except Exception as e:
                logger.warning(f"[Orchestrator] PDF generation failed: {e}")

        # Persist completed session
        last_score = pipeline.state.judge_scores[-1].score if pipeline.state.judge_scores else None
        storage.save_session(
            trace_id=trace_id,
            query=query,
            status="completed",
            score=last_score,
            report_markdown=report.markdown_report,
            report_data=report.model_dump(),
        )

        logger.info(f"[Orchestrator] Research complete | trace={trace_id}")
        return {
            "trace_id": trace_id,
            "report": report,
            "markdown_path": markdown_path,
            "pdf_path": pdf_path,
        }

    except Exception as e:
        logger.error(f"[Orchestrator] Pipeline failed: {e}", exc_info=True)
        storage.save_session(trace_id=trace_id, query=query, status="failed")
        raise
