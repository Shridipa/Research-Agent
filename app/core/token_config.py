"""
Centralized token configuration for cost and stability optimization.
Ensures OpenRouter free-tier compatibility and prevents 402/429 errors.
"""

PLANNER_MAX_TOKENS = 300
SEARCH_MAX_TOKENS = 400
JUDGE_MAX_TOKENS = 200
REPORT_MAX_TOKENS = 800
DEFAULT_MAX_TOKENS = 400

# Absolute hard cap — never request more than this from any free API
ABSOLUTE_MAX_TOKENS = 800


def safe_max_tokens(requested: int) -> int:
    """Clamp any token request to the absolute maximum."""
    return min(requested, ABSOLUTE_MAX_TOKENS)


def estimate_tokens(messages: list[dict]) -> int:
    """
    A very rough estimation of token count based on string length.
    Typically, 1 token is ~4 chars in English text.
    """
    text = " ".join(str(m.get("content", "")) for m in messages)
    return max(1, len(text) // 4)


def truncate_text(text: str, limit: int = 3000) -> str:
    """
    Compresses massive text blobs (e.g. scraped websites) before passing to LLM.
    """
    if not text:
        return ""
    if len(text) <= limit:
        return text
    return text[:limit] + "\n\n...[TRUNCATED FOR LENGTH]..."
