"""
Planner Agent: Breaks down a research query into a structured research plan.
Generates subtopics, search queries, and identifies critical areas.
"""
import json

from app.services.openai_service import Runner
from app.utils.prompts import PLANNER_PROMPT
from app.utils.logging import setup_logger
from app.utils.json_utils import safe_parse_json

from app.core.token_config import PLANNER_MAX_TOKENS

logger = setup_logger("planner_agent")

PLANNER_SYSTEM = """You are an expert research strategist and planner. 
You break down complex queries into structured research plans.
Return ONLY compact JSON with:
- search_queries
- goals
- key_topics

Keep output under 150 words.
Always respond with valid JSON matching the specified schema."""

runner = Runner(agent_name="PlannerAgent", system_prompt=PLANNER_SYSTEM)


async def run_planner(query: str, trace_id: str | None = None) -> dict:
    """
    Generate a structured research plan for the given query.
    Returns dict with 'plan', 'subtopics', 'search_queries', 'must_cover'.
    """
    logger.info(f"[PlannerAgent] Planning research for: {query[:80]}")
    prompt = PLANNER_PROMPT.format(query=query)
    raw = await runner.run(
        user_message=prompt, 
        trace_id=trace_id, 
        max_tokens=PLANNER_MAX_TOKENS
    )

    parsed = safe_parse_json(raw)
    if not parsed:
        logger.warning("[PlannerAgent] Could not parse JSON. Using fallback plan.")
        parsed = {
            "plan": f"Research the topic: {query}",
            "subtopics": [query],
            "search_queries": [query],
            "must_cover": ["Key facts", "Recent developments", "Expert opinions"],
        }

    logger.info(f"[PlannerAgent] Plan created with {len(parsed.get('search_queries', []))} queries")
    return parsed
