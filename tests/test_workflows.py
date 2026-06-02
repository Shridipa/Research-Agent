"""
Unit and integration tests for the Multi-Agent Research Assistant.
Tests cover schemas, tools, agents, and the research pipeline.
"""
import asyncio
import pytest
import pytest_asyncio

from app.schemas.judgment import Judgment
from app.schemas.evidence import Evidence
from app.schemas.report import ResearchReport, Reference
from app.schemas.workflow import WorkflowState
from app.utils.formatter import truncate, clean_text, slugify, word_count
from app.utils.json_utils import safe_parse_json, pretty_json
from app.tools.citation_tool import (
    deduplicate_references,
    format_reference,
    validate_citations,
    extract_citations,
)


# ── Schema Tests ───────────────────────────────────────────────────────────────

class TestJudgmentSchema:
    def test_valid_judgment(self):
        j = Judgment(
            is_good_enough=True,
            score=0.9,
            reason="Sufficient evidence.",
            missing_information=[],
            confidence=0.95,
            source_quality=0.85,
            freshness_score=0.8,
        )
        assert j.score == 0.9
        assert j.is_good_enough is True

    def test_score_bounds(self):
        with pytest.raises(Exception):
            Judgment(
                is_good_enough=False,
                score=1.5,  # out of bounds
                reason="test",
                confidence=0.5,
                source_quality=0.5,
                freshness_score=0.5,
            )


class TestEvidenceSchema:
    def test_valid_evidence(self):
        e = Evidence(
            title="Test Article",
            url="https://example.com/article",
            summary="A useful test article.",
            source_type="article",
            relevance_score=0.8,
            markdown_content="# Test\nThis is the content.",
        )
        assert e.title == "Test Article"
        assert e.relevance_score == 0.8


class TestWorkflowState:
    def test_default_state(self):
        state = WorkflowState()
        assert state.current_step == "INIT"
        assert state.final_status == "pending"
        assert state.searches_completed == 0

    def test_state_update(self):
        state = WorkflowState(current_step="JUDGING", searches_completed=3, pages_scraped=15)
        assert state.current_step == "JUDGING"
        assert state.searches_completed == 3


# ── Utility Tests ──────────────────────────────────────────────────────────────

class TestFormatter:
    def test_truncate(self):
        text = "A" * 100
        result = truncate(text, max_chars=50)
        assert len(result) <= 53  # 50 + "..."

    def test_truncate_short(self):
        text = "Short text"
        assert truncate(text, max_chars=100) == "Short text"

    def test_clean_text(self):
        text = "Hello\n\n\n\n\nWorld   extra"
        result = clean_text(text)
        assert "\n\n\n" not in result
        assert "   " not in result

    def test_slugify(self):
        assert slugify("Hello World! Test") == "hello-world-test"

    def test_word_count(self):
        assert word_count("hello world foo bar") == 4


class TestJsonUtils:
    def test_safe_parse_valid(self):
        result = safe_parse_json('{"key": "value"}')
        assert result == {"key": "value"}

    def test_safe_parse_markdown_block(self):
        text = '```json\n{"key": "value"}\n```'
        result = safe_parse_json(text)
        assert result == {"key": "value"}

    def test_safe_parse_invalid(self):
        result = safe_parse_json("not json at all")
        assert result is None

    def test_pretty_json(self):
        data = {"a": 1, "b": [1, 2, 3]}
        result = pretty_json(data)
        assert '"a": 1' in result


# ── Citation Tool Tests ────────────────────────────────────────────────────────

class TestCitationTool:
    def test_deduplicate_references(self):
        refs = [
            {"title": "Article A", "url": "https://a.com"},
            {"title": "Article B", "url": "https://b.com"},
            {"title": "Article A duplicate", "url": "https://a.com"},
        ]
        result = deduplicate_references(refs)
        assert len(result) == 2

    def test_format_reference(self):
        ref = format_reference(1, "Test Article", "https://test.com")
        assert "[1]" in ref
        assert "Test Article" in ref
        assert "https://test.com" in ref

    def test_extract_citations(self):
        text = "According to [1] and [2], the results in [3] are clear."
        citations = extract_citations(text)
        assert set(citations) == {"1", "2", "3"}

    def test_validate_citations_valid(self):
        text = "See [1] and [2] for details."
        refs = [{"title": "A", "url": "https://a.com"}, {"title": "B", "url": "https://b.com"}]
        result = validate_citations(text, refs)
        assert result["valid"] is True
        assert result["missing_references"] == []

    def test_validate_citations_missing(self):
        text = "See [1] and [5] for details."
        refs = [{"title": "A", "url": "https://a.com"}]
        result = validate_citations(text, refs)
        assert result["valid"] is False
        assert 5 in result["missing_references"]


# ── Pipeline Mock Tests ────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_workflow_state_is_running():
    """Test that workflow state correctly tracks status."""
    state = WorkflowState(final_status="running", current_step="SEARCHING")
    assert state.final_status == "running"
    assert state.current_step == "SEARCHING"


@pytest.mark.asyncio
async def test_evidence_collection():
    """Test that evidence list accumulates correctly."""
    state = WorkflowState()
    ev = Evidence(
        title="Test",
        url="https://test.com",
        summary="Test summary",
        source_type="web",
        relevance_score=0.7,
        markdown_content="content",
    )
    state.evidence_collected.append(ev)
    assert len(state.evidence_collected) == 1
    assert state.evidence_collected[0].title == "Test"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
