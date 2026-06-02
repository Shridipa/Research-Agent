"""
Answer Tool: Wraps the Olostep Answer API.
Returns a direct AI answer to a query with source citations.
"""
from app.services.search_provider import unified_search
from app.utils.logging import setup_logger

logger = setup_logger("answer_tool")


async def answer_query(query: str) -> dict:
    """
    Call Olostep's Answer API with the given query.
    Returns normalized answer dict with 'answer' and 'sources' fields.
    """
    logger.info(f"[AnswerTool] Query: {query[:100]}")
    try:
        search_results = await unified_search(query, num_results=1)
        if search_results:
            first = search_results[0]
            result = {
                "answer": first.get("content", ""),
                "sources": [{"url": first.get("url", ""), "title": first.get("title", "")}]
            }
        else:
            result = {"answer": "", "sources": []}
    except Exception as e:
        logger.warning(f"[AnswerTool] Search failed: {e}")
        result = {"answer": "", "sources": []}
        
    logger.info(f"[AnswerTool] Got answer ({len(result.get('answer',''))} chars)")
    return result
