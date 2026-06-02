"""
Citation Agent: Validates and formats all references in the research report.
Deduplicates sources, detects unsupported claims, and builds a clean bibliography.
"""
from app.services.openai_service import chat_completion
from app.schemas.report import ResearchReport, Reference
from app.tools.citation_tool import (
    deduplicate_references,
    format_reference,
    validate_citations,
)
from app.utils.logging import setup_logger

logger = setup_logger("citation_agent")

CITATION_SYSTEM = """You are a professional academic citation editor.
Ensure that all claims in research reports are properly cited, references are formatted consistently,
and the bibliography is complete and accurate."""


async def run_citation_agent(
    report: ResearchReport,
    trace_id: str | None = None,
) -> ResearchReport:
    """
    Validate and clean citations in the report.
    Returns an updated ResearchReport with validated references.
    """
    logger.info("[CitationAgent] Validating citations...")

    # Deduplicate references
    ref_dicts = [{"title": r.title, "url": r.url} for r in report.references]
    unique_refs = deduplicate_references(ref_dicts)

    # Rebuild Reference objects
    clean_references = [
        Reference(
            title=r["title"],
            url=r["url"],
            in_text_citation=f"[{i}]",
        )
        for i, r in enumerate(unique_refs, 1)
    ]

    # Validate citations in the text
    validation = validate_citations(
        report.markdown_report,
        [{"title": r.title, "url": r.url} for r in clean_references],
    )

    if not validation["valid"]:
        logger.warning(
            f"[CitationAgent] Missing references for citation indices: {validation['missing_references']}"
        )

    # Build formatted bibliography section
    bibliography = "\n\n## References\n\n" + "\n".join(
        format_reference(i, r.title, r.url) for i, r in enumerate(clean_references, 1)
    )

    # Append or replace references section in the markdown report
    md = report.markdown_report
    if "## References" in md:
        md = md[: md.index("## References")]
    md = md.rstrip() + "\n\n" + bibliography

    updated_report = report.model_copy(
        update={"references": clean_references, "markdown_report": md}
    )

    logger.info(
        f"[CitationAgent] Done. {len(clean_references)} unique references validated."
    )
    return updated_report
