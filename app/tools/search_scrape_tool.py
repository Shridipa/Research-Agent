"""
Search + Scrape Tool: Combines Olostep Search and Scrape into a single step.
Searches the web then scrapes the top result pages concurrently.
"""
from app.services.search_provider import unified_search
from app.utils.logging import setup_logger

logger = setup_logger("search_scrape_tool")


async def search_and_scrape(query: str, num_results: int = 5) -> list[dict]:
    """
    Search and scrape results for a query.
    Returns a list of enriched result dicts including markdown_content.
    """
    logger.info(f"[SearchScrapeTool] Query: {query[:100]} | Max results: {num_results}")
    results = await unified_search(query, num_results=num_results)
    # The results from Tavily already contain detailed 'content' and 'url', 
    # so we alias 'content' to 'markdown_content' to remain compatible with pipeline.
    for r in results:
        r["markdown_content"] = r.get("content", "")
    logger.info(f"[SearchScrapeTool] Processed {len(results)} results")
    return results
