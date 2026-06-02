"""
Manager Agent: Orchestrates the entire research workflow.
Decides next actions, delegates to specialists, controls research depth,
maintains workflow memory, and prevents hallucination loops.
"""
from app.services.openai_service import chat_completion
from app.schemas.workflow import WorkflowState
from app.schemas.judgment import Judgment
from app.utils.prompts import MANAGER_PROMPT
from app.utils.json_utils import safe_parse_json
from app.utils.logging import setup_logger
from app.core.token_config import PLANNER_MAX_TOKENS

logger = setup_logger("manager_agent")

MANAGER_SYSTEM = """You are the orchestrating manager of a multi-agent AI research system.
You make decisions about what actions to take next based on the current state of the research workflow.
Always respond with valid JSON: {"action": "...", "reasoning": "...", "params": {}}

Valid actions: plan, answer, search_scrape, judge, analyze, done
"""


async def run_manager(
    query: str,
    state: WorkflowState,
    last_score: float = 0.0,
    trace_id: str | None = None,
) -> dict:
    """
    Decide the next action to take in the research workflow.
    Returns a dict with 'action', 'reasoning', and 'params'.
    """
    prompt = MANAGER_PROMPT.format(
        query=query,
        current_step=state.current_step,
        searches_completed=state.searches_completed,
        pages_scraped=state.pages_scraped,
        evidence_count=len(state.evidence_collected),
        last_score=f"{last_score:.2f}" if last_score else "N/A",
    )

    messages = [
        {"role": "system", "content": MANAGER_SYSTEM},
        {"role": "user", "content": prompt},
    ]

    raw = await chat_completion(messages, temperature=0.1, max_tokens=PLANNER_MAX_TOKENS)
    parsed = safe_parse_json(raw)

    if not parsed or "action" not in parsed:
        # Fallback logic based on state
        if state.current_step == "INIT":
            parsed = {"action": "plan", "reasoning": "Starting workflow.", "params": {}}
        elif len(state.evidence_collected) == 0:
            parsed = {"action": "answer", "reasoning": "No evidence yet.", "params": {}}
        elif last_score >= 0.85:
            parsed = {"action": "analyze", "reasoning": "Evidence is sufficient.", "params": {}}
        else:
            parsed = {"action": "search_scrape", "reasoning": "Need more evidence.", "params": {}}

    logger.info(f"[ManagerAgent] Decision: {parsed['action']} | {parsed.get('reasoning', '')[:80]}")
    return parsed
