"""
Summarizer Agent: Compresses scraped content into concise summaries.
- Uses Gemini for high-quality summarization when quota is available.
- Falls back to local extractive summarization (sumy LSA) when Gemini quota is exhausted.
- Caches summaries by URL to avoid duplicate LLM calls.
"""
import hashlib
from app.services.openai_service import chat_completion, _quota_exhausted
from app.utils.prompts import SUMMARIZER_PROMPT
from app.utils.formatter import truncate, word_count
from app.utils.logging import setup_logger
from app.core.token_config import SEARCH_MAX_TOKENS, truncate_text

logger = setup_logger("summarizer_agent")

SUMMARIZER_SYSTEM = """You are an expert content analyst and summarizer.
Compress content into dense, fact-rich summaries. Preserve statistics, names, dates, and sources.
Return clean markdown."""

MAX_INPUT_CHARS = 12000

# ── In-memory URL→summary cache ───────────────────────────────────────────────
_summary_cache: dict[str, str] = {}


def _cache_key(url: str, content: str) -> str:
    """Generate a cache key from URL + first 200 chars of content."""
    raw = f"{url}::{content[:200]}"
    return hashlib.md5(raw.encode()).hexdigest()


# ── Local extractive fallback ──────────────────────────────────────────────────
def _local_extractive_summary(content: str, sentence_count: int = 8) -> str:
    """
    Perform local extractive summarization using sumy LSA.
    Falls back to a simple truncation if sumy itself fails.
    """
    try:
        from sumy.parsers.plaintext import PlaintextParser
        from sumy.nlp.tokenizers import Tokenizer
        from sumy.summarizers.lsa import LsaSummarizer
        from sumy.nlp.stemmers import Stemmer
        from sumy.utils import get_stop_words

        parser = PlaintextParser.from_string(content, Tokenizer("english"))
        stemmer = Stemmer("english")
        summarizer = LsaSummarizer(stemmer)
        summarizer.stop_words = get_stop_words("english")
        sentences = summarizer(parser.document, sentence_count)
        return " ".join(str(s) for s in sentences)
    except Exception as e:
        logger.warning(f"[SummarizerAgent] Local sumy fallback failed: {e}. Using plain truncation.")
        # Last-resort: just return first 800 chars
        return content[:800].strip() + "..."


async def summarize_content(
    content: str,
    url: str = "",
    title: str = "",
    trace_id: str | None = None,
) -> str:
    """
    Summarize a long piece of web content.
    Returns a compressed markdown summary.
    Priority:
      1. Cache hit → instant return
      2. Gemini available → LLM summary
      3. Quota exhausted → local extractive summary
    """
    if not content or not content.strip():
        return ""

    # ── Cache check ───────────────────────────────────────────────────────────
    key = _cache_key(url, content)
    if key in _summary_cache:
        logger.info(f"[SummarizerAgent] Cache HIT for {url[:60]}")
        return _summary_cache[key]

    words = word_count(content)
    logger.info(f"[SummarizerAgent] Input: {words} words from {url[:60]}")

    # ── Quota exhausted → use local summarization ─────────────────────────────
    if _quota_exhausted:
        logger.warning("[SummarizerAgent] Gemini quota exhausted — using local extractive summary.")
        summary = _local_extractive_summary(truncate_text(content, 6000))
        _summary_cache[key] = summary
        return summary

    # ── Gemini summarization ──────────────────────────────────────────────────
    truncated_content = truncate_text(content, 4000)
    prompt = SUMMARIZER_PROMPT.format(
        url=url,
        title=title or "Unknown Source",
        content=truncated_content,
    )

    messages = [
        {"role": "system", "content": SUMMARIZER_SYSTEM},
        {"role": "user", "content": prompt},
    ]

    summary = await chat_completion(messages, temperature=0.1, max_tokens=SEARCH_MAX_TOKENS)

    # If Gemini returned the unavailability message, fall back to local
    if summary.startswith("⚠️"):
        logger.warning("[SummarizerAgent] Gemini returned failure message — using local extractive summary.")
        summary = _local_extractive_summary(truncate_text(content, 6000))

    _summary_cache[key] = summary
    logger.info(f"[SummarizerAgent] Summary: {word_count(summary)} words")
    return summary
