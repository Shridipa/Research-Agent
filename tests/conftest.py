"""
pytest conftest: Shared fixtures for all tests.
"""
import pytest
import asyncio
from app.schemas.evidence import Evidence
from app.schemas.judgment import Judgment
from app.schemas.workflow import WorkflowState


@pytest.fixture
def sample_evidence() -> list[Evidence]:
    """Reusable list of Evidence objects for testing."""
    return [
        Evidence(
            title="AI Research Trends 2025",
            url="https://example.com/ai-trends",
            summary="AI is rapidly evolving with LLMs leading the way in 2025.",
            source_type="article",
            relevance_score=0.92,
            markdown_content="# AI Trends\n\nLarge language models continue to dominate AI research in 2025.",
        ),
        Evidence(
            title="OpenAI GPT-5 Analysis",
            url="https://techblog.example.com/gpt5",
            summary="GPT-5 demonstrates significant capability improvements over previous models.",
            source_type="blog",
            relevance_score=0.88,
            markdown_content="## GPT-5\n\nOpenAI's GPT-5 shows major improvements in reasoning and code generation.",
        ),
    ]


@pytest.fixture
def sample_judgment() -> Judgment:
    """Reusable Judgment object for testing."""
    return Judgment(
        is_good_enough=True,
        score=0.91,
        reason="Evidence is comprehensive and well-sourced.",
        missing_information=[],
        confidence=0.95,
        source_quality=0.88,
        freshness_score=0.85,
    )


@pytest.fixture
def initial_workflow_state() -> WorkflowState:
    """Clean workflow state for pipeline tests."""
    return WorkflowState()
