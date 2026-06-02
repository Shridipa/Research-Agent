"""
Search Provider Service: Unified search interface with provider fallback chain.
Priority: Serper (primary) → Tavily → DuckDuckGo (always-free fallback)
"""
import asyncio
import httpx
from typing import Any

from app.config import settings
from app.utils.logging import setup_logger

logger = setup_logger("search_provider")


# ── Serper Provider ───────────────────────────────────────────────────────────

async def serper_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """
    Search using Serper.dev Google Search API.
    Requires SERPER_API_KEY in env. 2500 free queries/month.
    """
    api_key = settings.SERPER_API_KEY
    if not api_key:
        raise ValueError("SERPER_API_KEY not configured.")

    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json",
    }
    payload = {"q": query, "num": max_results}

    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(
            "https://google.serper.dev/search",
            json=payload,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()

    results = []
    for r in data.get("organic", []):
        results.append({
            "title": r.get("title", "Unknown"),
            "url": r.get("link", ""),
            "content": r.get("snippet", ""),
            "source": "serper",
        })
    logger.info(f"[Serper] Returned {len(results)} results for: {query[:60]}")
    return results


# ── Tavily Provider ───────────────────────────────────────────────────────────

async def tavily_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """
    Search using Tavily API (advanced mode).
    Requires TAVILY_API_KEY in env. Skipped silently if key is placeholder.
    """
    api_key = settings.TAVILY_API_KEY
    if not api_key or api_key.startswith("tvly-your"):
        raise ValueError("Tavily API key is a placeholder — skipping.")

    try:
        from tavily import AsyncTavilyClient
    except ImportError:
        raise ImportError("tavily-python not installed.")

    client = AsyncTavilyClient(api_key=api_key)
    response = await client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_raw_content=False,
    )

    results = []
    for r in response.get("results", []):
        results.append({
            "title": r.get("title", "Unknown"),
            "url": r.get("url", ""),
            "content": r.get("content", ""),
            "source": "tavily",
        })
    logger.info(f"[Tavily] Returned {len(results)} results for: {query[:60]}")
    return results


# ── DuckDuckGo Fallback ───────────────────────────────────────────────────────

def duckduckgo_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """
    Always-free DuckDuckGo fallback. No API key required.
    Runs synchronously (wrapped in thread pool for async pipelines).
    """
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        raise ImportError("duckduckgo-search not installed. Run: pip install duckduckgo-search")

    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            results.append({
                "title": r.get("title", "Unknown"),
                "url": r.get("href", ""),
                "content": r.get("body", ""),
                "source": "duckduckgo",
            })

    logger.info(f"[DuckDuckGo] Returned {len(results)} results for: {query[:60]}")
    return results


async def duckduckgo_search_async(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Async wrapper for DuckDuckGo search using thread pool."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, duckduckgo_search, query, max_results)


# ── Unified Search with Fallback Chain ───────────────────────────────────────

async def unified_search(query: str, num_results: int = 5) -> list[dict[str, Any]]:
    """
    Execute search via provider fallback chain:
        1. Serper (primary — 2500 free/month)
        2. Tavily (if key configured)
        3. DuckDuckGo (always free, no API key)
    Returns results from the first provider that succeeds with non-empty results.
    """
    # 1. Serper
    try:
        results = await serper_search(query, max_results=num_results)
        if results:
            return results
        logger.warning("[Search] Serper returned empty results. Trying Tavily...")
    except Exception as e:
        logger.warning(f"[Search] Serper failed: {e}. Trying Tavily...")

    # 2. Tavily
    try:
        results = await tavily_search(query, max_results=num_results)
        if results:
            return results
        logger.warning("[Search] Tavily returned empty results. Trying DuckDuckGo...")
    except Exception as e:
        logger.warning(f"[Search] Tavily failed: {e}. Trying DuckDuckGo...")

    # 3. DuckDuckGo (never fails unless network is completely down)
    try:
        results = await duckduckgo_search_async(query, max_results=num_results)
        if results:
            return results
    except Exception as e:
        logger.error(f"[Search] DuckDuckGo also failed: {e}")

    logger.error(f"[Search] All providers exhausted for: {query[:60]}")
    return []
