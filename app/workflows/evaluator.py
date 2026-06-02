"""
Evaluator: Encapsulates Judge evaluation logic and evidence scoring thresholds.
Used by the research pipeline to decide whether to continue or finalize research.
"""
from app.agents.judge import run_judge
from app.schemas.evidence import Evidence
from app.schemas.judgment import Judgment
from app.constants import EVIDENCE_SCORE_THRESHOLD
from app.utils.logging import setup_logger

logger = setup_logger("evaluator")


async def evaluate_evidence(
    query: str,
    evidence_list: list[Evidence],
    trace_id: str | None = None,
) -> tuple[Judgment, bool]:
    """
    Run the Judge agent and determine if the evidence is sufficient to proceed.

    Returns:
        (judgment, should_continue_research)
        - should_continue_research=True  means more research is needed
        - should_continue_research=False means evidence is good enough
    """
    if not evidence_list:
        logger.info("[Evaluator] No evidence to evaluate — forcing more research.")
        dummy = Judgment(
            is_good_enough=False,
            score=0.0,
            reason="No evidence has been collected yet.",
            missing_information=["Any relevant information about the topic."],
            confidence=1.0,
            source_quality=0.0,
            freshness_score=0.0,
        )
        return dummy, True

    judgment = await run_judge(query, evidence_list, trace_id=trace_id)
    should_continue = not judgment.is_good_enough or judgment.score < EVIDENCE_SCORE_THRESHOLD

    logger.info(
        f"[Evaluator] Score={judgment.score:.2f} | "
        f"Threshold={EVIDENCE_SCORE_THRESHOLD} | "
        f"Continue={should_continue}"
    )
    return judgment, should_continue
