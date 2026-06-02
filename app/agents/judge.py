"""
Judge Agent: Evaluates collected evidence quality, completeness, and recency.
Returns a structured Judgment. Gracefully handles quota exhaustion by marking
evidence as sufficient to stop the pipeline from looping endlessly.
"""
from app.services.openai_service import Runner, structured_completion, _quota_exhausted
from app.schemas.judgment import Judgment
from app.schemas.evidence import Evidence
from app.utils.prompts import JUDGE_PROMPT
from app.utils.logging import setup_logger
from app.utils.formatter import truncate
from app.core.token_config import JUDGE_MAX_TOKENS

logger = setup_logger("judge_agent")

JUDGE_SYSTEM = """You are a rigorous evidence quality evaluator for an AI research system.
Be critical, precise, and honest in your assessments.
Always respond with valid JSON matching the Judgment schema exactly."""

runner = Runner(agent_name="JudgeAgent", system_prompt=JUDGE_SYSTEM)

# How many evidence pieces we need before we can do a simple local pass
MIN_EVIDENCE_FOR_LOCAL_JUDGE = 3


def _build_evidence_summary(evidence_list: list[Evidence]) -> str:
    """Create a compact summary of collected evidence for the judge."""
    if not evidence_list:
        return "No evidence collected yet."
    lines = []
    for i, ev in enumerate(evidence_list, 1):
        lines.append(
            f"{i}. [{ev.source_type}] {ev.title}\n"
            f"   URL: {ev.url}\n"
            f"   Relevance: {ev.relevance_score:.2f}\n"
            f"   Summary: {truncate(ev.summary, 200)}"
        )
    return "\n\n".join(lines)


def _local_judge(evidence_list: list[Evidence], query: str) -> Judgment:
    """
    Simple local heuristic judge when LLM is unavailable.
    Considers evidence sufficient if we have enough high-relevance pieces.
    """
    if not evidence_list:
        return Judgment(
            is_good_enough=False,
            score=0.1,
            reason="No evidence collected.",
            missing_information=["No evidence collected yet."],
            confidence=0.1,
            source_quality=0.1,
            freshness_score=0.5,
        )

    high_relevance = [e for e in evidence_list if e.relevance_score >= 0.6]
    score = min(1.0, len(high_relevance) / 5.0)
    is_sufficient = len(evidence_list) >= MIN_EVIDENCE_FOR_LOCAL_JUDGE

    return Judgment(
        is_good_enough=is_sufficient,
        score=round(score, 2),
        reason=(
            f"Local heuristic judge: {len(evidence_list)} evidence pieces collected "
            f"({len(high_relevance)} high-relevance). LLM unavailable."
        ),
        missing_information=[] if is_sufficient else ["More sources needed."],
        confidence=0.5,
        source_quality=round(score, 2),
        freshness_score=0.5,
    )


async def run_judge(
    query: str,
    evidence_list: list[Evidence],
    trace_id: str | None = None,
) -> Judgment:
    """
    Evaluate the quality of the collected evidence for the given query.
    Returns a structured Judgment Pydantic model.

    If Gemini quota is exhausted, falls back to local heuristic judge
    and marks evidence as sufficient to avoid infinite retry loops.
    """
    logger.info(f"[JudgeAgent] Evaluating {len(evidence_list)} evidence pieces")

    # ── Quota exhausted: use local judge to break the loop ────────────────────
    if _quota_exhausted:
        logger.warning("[JudgeAgent] Gemini quota exhausted — using local heuristic judge.")
        judgment = _local_judge(evidence_list, query)
        logger.info(f"[JudgeAgent] Local Score={judgment.score:.2f} | Sufficient={judgment.is_good_enough}")
        return judgment

    # ── LLM judge ─────────────────────────────────────────────────────────────
    evidence_summary = _build_evidence_summary(evidence_list)
    prompt = JUDGE_PROMPT.format(query=query, evidence_summary=evidence_summary)

    messages = [
        {"role": "system", "content": JUDGE_SYSTEM},
        {"role": "user", "content": prompt},
    ]

    try:
        judgment = await structured_completion(messages, Judgment, max_tokens=JUDGE_MAX_TOKENS)

        # If LLM returned empty/default (quota hit mid-call), use local judge
        if judgment.score == 0.0 and not judgment.reason:
            logger.warning("[JudgeAgent] LLM returned empty judgment — using local heuristic.")
            judgment = _local_judge(evidence_list, query)

    except Exception as e:
        logger.warning(f"[JudgeAgent] Structured completion failed: {e}. Using local fallback.")
        judgment = _local_judge(evidence_list, query)

    logger.info(f"[JudgeAgent] Score={judgment.score:.2f} | Good enough={judgment.is_good_enough}")
    return judgment
