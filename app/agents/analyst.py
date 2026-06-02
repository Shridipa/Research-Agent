"""
Analyst Agent: Converts collected evidence into a comprehensive, professional research report.
Produces executive summary, key findings, detailed analysis, and implications.
Falls back to a locally-assembled report when Gemini quota is exhausted.
"""
from app.services.openai_service import structured_completion, chat_completion, _quota_exhausted
from app.schemas.report import ResearchReport, Reference
from app.schemas.evidence import Evidence
from app.utils.prompts import ANALYST_PROMPT
from app.utils.formatter import truncate
from app.utils.logging import setup_logger
from app.core.token_config import REPORT_MAX_TOKENS, truncate_text

logger = setup_logger("analyst_agent")

ANALYST_SYSTEM = """You are a world-class research analyst and technical writer.
Write comprehensive, professional research reports in structured markdown.
Always cite your sources using [n] notation. Be thorough, insightful, and analytical.
Keep report concise but insightful. Target 700–1200 words maximum.
Only use provided evidence. Do not fabricate facts.
If evidence is insufficient, explicitly say so. Cite URLs whenever possible."""


def _build_evidence_block(evidence_list: list[Evidence]) -> str:
    """Build a formatted evidence block for the analyst prompt."""
    blocks = []
    for i, ev in enumerate(evidence_list, 1):
        blocks.append(
            f"[{i}] Source: {ev.title}\nURL: {ev.url}\nType: {ev.source_type}\n"
            f"Relevance: {ev.relevance_score:.2f}\n\n{truncate_text(ev.markdown_content, 2500)}"
        )
    return "\n\n---\n\n".join(blocks)


def _build_local_fallback_report(query: str, evidence_list: list[Evidence]) -> str:
    """Build a rough markdown report locally using only the evidence summaries."""
    lines = [
        f"# Research Report: {query}",
        "",
        "⚠️ **Note:** This report was generated using local extractive summarization because the AI quota was exhausted.",
        "",
        "## Executive Summary",
        "The AI provider was unavailable to synthesize a full report. Below is a compiled summary of the evidence gathered.",
        "",
        "## Key Findings",
    ]
    
    for i, ev in enumerate(evidence_list, 1):
        lines.append(f"- [{i}] **{ev.title}**: {truncate(ev.summary, 150)}")
        
    lines.extend([
        "",
        "## Detailed Analysis",
        "*(Detailed AI synthesis is unavailable)*",
        ""
    ])
    
    for i, ev in enumerate(evidence_list, 1):
        lines.append(f"### [{i}] {ev.title}")
        lines.append(f"**URL:** {ev.url}")
        lines.append(f"{ev.summary}")
        lines.append("")
        
    return "\n".join(lines)


async def run_analyst(
    query: str,
    evidence_list: list[Evidence],
    trace_id: str | None = None,
) -> ResearchReport:
    """
    Generate a professional research report from evidence.
    Returns a structured ResearchReport Pydantic model.
    Falls back to a locally-assembled report if Gemini quota is exhausted.
    """
    logger.info(f"[AnalystAgent] Generating report for: {query[:80]}")

    # ── Quota exhausted: use local fallback ───────────────────────────────────
    if _quota_exhausted:
        logger.warning("[AnalystAgent] Gemini quota exhausted — using local report assembly.")
        markdown_report = _build_local_fallback_report(query, evidence_list)
    else:
        # ── LLM Report Generation ─────────────────────────────────────────────
        evidence_block = _build_evidence_block(evidence_list)
        prompt = ANALYST_PROMPT.format(query=query, evidence=evidence_block)

        messages = [
            {"role": "system", "content": ANALYST_SYSTEM},
            {"role": "user", "content": prompt},
        ]

        markdown_report = await chat_completion(messages, temperature=0.3, max_tokens=REPORT_MAX_TOKENS)
        
        # If Gemini returned failure string mid-call, fallback to local
        if markdown_report.startswith("⚠️"):
            logger.warning("[AnalystAgent] Gemini returned failure message — using local report assembly.")
            markdown_report = _build_local_fallback_report(query, evidence_list)

    logger.info(f"[AnalystAgent] Report generated ({len(markdown_report)} chars)")

    # Build structured references from evidence
    references = [
        Reference(
            title=ev.title,
            url=ev.url,
            in_text_citation=f"[{i}]",
        )
        for i, ev in enumerate(evidence_list, 1)
    ]

    # Extract title from the first markdown heading
    title = query
    for line in markdown_report.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break

    # Build executive summary (first paragraph after title)
    executive_summary = ""
    lines = markdown_report.splitlines()
    capture = False
    for line in lines:
        if line.startswith("## Executive Summary"):
            capture = True
            continue
        if capture and line.startswith("##"):
            break
        if capture and line.strip():
            executive_summary += line + " "
    executive_summary = executive_summary.strip() or "See full report below."

    # Extract key findings bullet points
    key_findings = []
    in_findings = False
    for line in markdown_report.splitlines():
        if "Key Findings" in line:
            in_findings = True
            continue
        if in_findings and line.startswith("##"):
            break
        if in_findings and line.startswith("- "):
            key_findings.append(line[2:].strip())

    report = ResearchReport(
        title=title,
        executive_summary=executive_summary,
        key_findings=key_findings or ["See detailed analysis in the full report."],
        context="",
        detailed_analysis="",
        implications="",
        references=references,
        markdown_report=markdown_report,
    )

    logger.info(f"[AnalystAgent] Report complete: '{title}'")
    return report
