"""
Extended tests: Tools, Services, and Pipeline integration tests.
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

from app.schemas.evidence import Evidence
from app.schemas.judgment import Judgment
from app.schemas.report import ResearchReport, Reference
from app.schemas.workflow import WorkflowState
from app.utils.formatter import truncate, clean_text, slugify, word_count
from app.utils.json_utils import safe_parse_json
from app.tools.citation_tool import (
    deduplicate_references,
    format_reference,
    validate_citations,
    extract_citations,
)
from app.workflows.evaluator import evaluate_evidence


# ── Formatter Tests ────────────────────────────────────────────────────────────

class TestFormatterEdgeCases:
    def test_truncate_exact_boundary(self):
        text = "A" * 8000
        result = truncate(text, max_chars=8000)
        assert len(result) == 8000  # Exact length, no truncation

    def test_truncate_with_word_boundary(self):
        text = "Hello World " * 100
        result = truncate(text, max_chars=50)
        assert result.endswith("...")
        assert len(result) <= 53

    def test_clean_text_strips_control_chars(self):
        text = "Hello\x00World\x07Test"
        result = clean_text(text)
        assert "\x00" not in result
        assert "\x07" not in result
        assert "Hello" in result

    def test_slugify_special_chars(self):
        result = slugify("Hello, World! 2025 #AI")
        assert " " not in result
        assert "#" not in result
        assert result == "hello-world-2025-ai"

    def test_word_count_empty(self):
        assert word_count("") == 0  # split("") returns []

    def test_word_count_multiline(self):
        text = "Line one\nLine two\nLine three"
        assert word_count(text) == 6


# ── JSON Utility Tests ─────────────────────────────────────────────────────────

class TestJsonUtilsEdgeCases:
    def test_safe_parse_nested(self):
        data = '{"nested": {"key": [1, 2, 3]}}'
        result = safe_parse_json(data)
        assert result["nested"]["key"] == [1, 2, 3]

    def test_safe_parse_json_in_noise(self):
        text = 'Some text before {"key": "value"} some text after'
        result = safe_parse_json(text)
        assert result == {"key": "value"}

    def test_safe_parse_empty_string(self):
        result = safe_parse_json("")
        assert result is None

    def test_safe_parse_list(self):
        result = safe_parse_json('[1, 2, 3]')
        assert result == [1, 2, 3]


# ── Citation Tool Extended Tests ───────────────────────────────────────────────

class TestCitationToolExtended:
    def test_deduplicate_preserves_order(self):
        refs = [
            {"title": "First", "url": "https://first.com"},
            {"title": "Second", "url": "https://second.com"},
            {"title": "Third", "url": "https://third.com"},
        ]
        result = deduplicate_references(refs)
        assert result[0]["title"] == "First"
        assert result[1]["title"] == "Second"
        assert result[2]["title"] == "Third"

    def test_deduplicate_empty(self):
        assert deduplicate_references([]) == []

    def test_extract_citations_no_citations(self):
        text = "This text has no citations."
        assert extract_citations(text) == []

    def test_extract_citations_multiple_same(self):
        text = "As per [1], and again [1] confirms this. Also see [2]."
        citations = extract_citations(text)
        assert citations.count("1") == 2
        assert "2" in citations

    def test_validate_citations_empty_refs(self):
        text = "No citations here."
        result = validate_citations(text, [])
        assert result["valid"] is True  # No citations, no refs → valid
        assert result["missing_references"] == []

    def test_format_reference_special_chars(self):
        ref = format_reference(5, "Article & More <Special>", "https://example.com/path?q=1")
        assert "[5]" in ref
        assert "https://example.com/path?q=1" in ref


# ── Schema Validation Tests ────────────────────────────────────────────────────

class TestSchemaValidation:
    def test_judgment_all_fields(self):
        j = Judgment(
            is_good_enough=False,
            score=0.42,
            reason="Evidence is too thin on technical details.",
            missing_information=["Technical implementation", "Cost analysis"],
            confidence=0.75,
            source_quality=0.6,
            freshness_score=0.9,
        )
        assert j.score == 0.42
        assert len(j.missing_information) == 2
        assert j.freshness_score == 0.9

    def test_evidence_relevance_bounds(self):
        with pytest.raises(Exception):
            Evidence(
                title="Test",
                url="https://test.com",
                summary="test",
                source_type="web",
                relevance_score=1.5,  # invalid: > 1.0
                markdown_content="test",
            )

    def test_report_with_references(self):
        report = ResearchReport(
            title="AI in Healthcare 2025",
            executive_summary="AI is transforming healthcare delivery.",
            key_findings=["Finding 1", "Finding 2"],
            context="Background context here.",
            detailed_analysis="Detailed analysis here.",
            implications="Major implications for the industry.",
            references=[
                Reference(
                    title="Healthcare AI Study",
                    url="https://example.com/study",
                    in_text_citation="[1]",
                )
            ],
            markdown_report="# AI in Healthcare 2025\n\nContent here [1].",
        )
        assert report.title == "AI in Healthcare 2025"
        assert len(report.references) == 1
        assert report.references[0].in_text_citation == "[1]"

    def test_workflow_state_evidence_list(self, sample_evidence):
        state = WorkflowState()
        state.evidence_collected.extend(sample_evidence)
        assert len(state.evidence_collected) == 2
        assert state.evidence_collected[0].source_type == "article"

    def test_workflow_state_judge_scores(self, sample_judgment):
        state = WorkflowState()
        state.judge_scores.append(sample_judgment)
        assert len(state.judge_scores) == 1
        assert state.judge_scores[0].score == 0.91


# ── Evaluator Tests ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_evaluator_no_evidence():
    """With no evidence, evaluator should force more research."""
    with patch("app.workflows.evaluator.run_judge") as mock_judge:
        judgment, should_continue = await evaluate_evidence("test query", [])
        # Should not even call run_judge when evidence is empty
        mock_judge.assert_not_called()
        assert should_continue is True
        assert judgment.score == 0.0


@pytest.mark.asyncio
async def test_evaluator_sufficient_evidence(sample_evidence, sample_judgment):
    """High-score judgment should stop research."""
    with patch("app.workflows.evaluator.run_judge", new_callable=AsyncMock) as mock_judge:
        mock_judge.return_value = sample_judgment  # score=0.91
        judgment, should_continue = await evaluate_evidence("test query", sample_evidence)
        assert should_continue is False
        assert judgment.score == 0.91


@pytest.mark.asyncio
async def test_evaluator_insufficient_evidence(sample_evidence):
    """Low-score judgment should trigger more research."""
    low_judgment = Judgment(
        is_good_enough=False,
        score=0.45,
        reason="Not enough data.",
        missing_information=["More sources needed"],
        confidence=0.6,
        source_quality=0.4,
        freshness_score=0.5,
    )
    with patch("app.workflows.evaluator.run_judge", new_callable=AsyncMock) as mock_judge:
        mock_judge.return_value = low_judgment
        judgment, should_continue = await evaluate_evidence("test query", sample_evidence)
        assert should_continue is True
        assert judgment.is_good_enough is False


# ── Storage Service Tests ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_storage_save_and_retrieve():
    """Test basic save + retrieve cycle using in-memory SQLite."""
    from app.services.storage_service import StorageService, Base, engine
    Base.metadata.create_all(bind=engine)
    svc = StorageService()

    session = svc.save_session(
        trace_id="test_trace_001",
        query="What is quantum computing?",
        status="completed",
        score=0.88,
    )
    assert session.trace_id == "test_trace_001"
    assert session.status == "completed"

    retrieved = svc.get_session_by_trace("test_trace_001")
    assert retrieved is not None
    assert retrieved.query == "What is quantum computing?"
    assert retrieved.score == 0.88


@pytest.mark.asyncio
async def test_storage_update_session():
    """Test that saving an existing trace_id updates rather than duplicates."""
    from app.services.storage_service import StorageService, Base, engine
    Base.metadata.create_all(bind=engine)
    svc = StorageService()
    trace = "test_trace_update_001"

    svc.save_session(trace_id=trace, query="Initial query", status="running")
    svc.save_session(trace_id=trace, query="Initial query", status="completed", score=0.95)

    all_sessions = svc.get_all_sessions()
    matching = [s for s in all_sessions if s.trace_id == trace]
    # Should be exactly one record (updated, not duplicated)
    assert len(matching) == 1
    assert matching[0].status == "completed"
    assert matching[0].score == 0.95


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
