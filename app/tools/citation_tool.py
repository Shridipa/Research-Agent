"""
Citation Tool: Validates, formats, and deduplicates research references.
"""
import re
from app.utils.logging import setup_logger

logger = setup_logger("citation_tool")


def deduplicate_references(references: list[dict]) -> list[dict]:
    """Remove duplicate references by URL."""
    seen_urls = set()
    unique = []
    for ref in references:
        url = ref.get("url", "").strip()
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique.append(ref)
    return unique


def format_reference(index: int, title: str, url: str) -> str:
    """Format a numbered reference entry."""
    return f"[{index}] {title}. <{url}>"


def extract_citations(text: str) -> list[str]:
    """Extract all [n] citation tags from markdown text."""
    return re.findall(r"\[(\d+)\]", text)


def validate_citations(text: str, references: list[dict]) -> dict:
    """
    Validate that all citation tags in text have corresponding references.
    Returns a validation report.
    """
    cited_indices = set(int(c) for c in extract_citations(text))
    ref_indices = set(range(1, len(references) + 1))
    missing = cited_indices - ref_indices
    unused = ref_indices - cited_indices
    return {
        "valid": len(missing) == 0,
        "missing_references": sorted(missing),
        "unused_references": sorted(unused),
        "total_citations": len(cited_indices),
    }
