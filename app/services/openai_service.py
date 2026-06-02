"""
LLM Service: Handles all interactions with Groq API.
Features:
  - High-speed inference using Llama 3.3 70b
  - Exponential backoff for transient errors
  - Semaphore throttling to avoid quota spikes
  - Graceful fallback returns (never crashes pipeline)
"""
import json
import uuid
import asyncio
from typing import Any, Type
from contextlib import contextmanager

from groq import AsyncGroq
from pydantic import BaseModel

from app.config import settings
from app.utils.logging import setup_logger
from app.core.token_config import DEFAULT_MAX_TOKENS

logger = setup_logger("llm_service")

# ── Client setup ──────────────────────────────────────────────────────────────

_client = AsyncGroq(api_key=settings.GROQ_API_KEY)

# ── Semaphore: max 5 concurrent LLM calls to avoid rate limits ───────────────
_llm_semaphore = asyncio.Semaphore(5)

# ── Quota state: once exhausted, skip LLM calls until reset ──────────────────
_quota_exhausted = False


def _is_quota_exhausted(error: Exception) -> bool:
    """Detect permanent quota exhaustion."""
    err_str = str(error).lower()
    return "quota" in err_str or "rate_limit" in err_str or "429" in err_str


def _is_transient_error(error: Exception) -> bool:
    """Detect transient errors that are safe to retry with backoff."""
    err_str = str(error).lower()
    return any(kw in err_str for kw in ["timeout", "connection", "unavailable", "internal"])


# ── Tracing helpers ───────────────────────────────────────────────────────────

class TraceContext:
    def __init__(self, name: str, trace_id: str | None = None):
        self.name = name
        self.trace_id = trace_id or gen_trace_id()
        self.spans: list[dict] = []

    def add_span(self, span_name: str, data: dict):
        self.spans.append({"span": span_name, "data": data})

    def to_dict(self) -> dict:
        return {"trace_id": self.trace_id, "name": self.name, "spans": self.spans}


def gen_trace_id() -> str:
    return f"trace_{uuid.uuid4().hex[:12]}"


@contextmanager
def custom_span(name: str, trace_id: str | None = None):
    logger.debug(f"[SPAN START] {name} (trace={trace_id})")
    try:
        yield
    finally:
        logger.debug(f"[SPAN END]   {name}")


def trace(workflow_name: str, trace_id: str):
    logger.info(f"[TRACE] Workflow='{workflow_name}' TraceID={trace_id}")


def flush_traces():
    logger.debug("[TRACES FLUSHED]")


# ── Core Groq execution helper ──────────────────────────────────────────────

async def _execute_llm(
    messages: list[dict],
    model_name: str,
    temperature: float,
    max_tokens: int,
    response_format: dict | None = None,
) -> str | None:
    """
    Execute an LLM API call using Groq.
    - Detects quota exhaustion.
    - Retries up to 3 times with exponential backoff for transient errors.
    """
    global _quota_exhausted

    if _quota_exhausted:
        logger.warning("[LLM] Quota exhausted — skipping LLM call.")
        return None

    # Groq needs specific keys for JSON mode
    kwargs = {
        "model": model_name,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if response_format:
        kwargs["response_format"] = response_format

    max_retries = 3
    for attempt in range(max_retries):
        try:
            async with _llm_semaphore:
                logger.info(f"[LLM] Attempting model={model_name} (attempt {attempt + 1})")
                response = await _client.chat.completions.create(**kwargs)
                return response.choices[0].message.content

        except Exception as e:
            if _is_quota_exhausted(e):
                logger.error(f"[LLM] ❌ PERMANENT QUOTA EXHAUSTION detected on {model_name}. Error: {e}")
                _quota_exhausted = True
                return None

            elif _is_transient_error(e):
                wait = 2 ** attempt
                logger.warning(f"[LLM] Transient error on {model_name} (attempt {attempt + 1}): {e}. Retrying in {wait}s...")
                await asyncio.sleep(wait)
                continue

            else:
                logger.error(f"[LLM] Non-retryable error on {model_name}: {e}")
                return None

    logger.error(f"[LLM] All {max_retries} attempts failed for {model_name}.")
    return None


def reset_quota_flag():
    global _quota_exhausted
    _quota_exhausted = False
    logger.info("[LLM] Quota exhaustion flag reset.")


# ── Public API ─────────────────────────────────────────────────────────────────

async def chat_completion(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> str:
    """Run a standard chat completion via Groq."""
    model_name = model or settings.FAST_MODEL

    response_text = await _execute_llm(messages, model_name, temperature, max_tokens)

    if response_text is None:
        return "⚠️ Unable to generate a response. AI provider temporarily unavailable."

    return response_text


async def structured_completion(
    messages: list[dict],
    schema: Type[BaseModel],
    model: str | None = None,
    temperature: float = 0.1,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> BaseModel:
    """Run a chat completion and parse as a Pydantic model."""
    model_name = model or settings.FAST_MODEL

    response_text = await _execute_llm(
        messages,
        model_name,
        temperature,
        max_tokens,
        response_format={"type": "json_object"},
    )

    if response_text is None:
        logger.warning("[LLM] structured_completion failed. Returning empty schema instance.")
        try:
            return schema()
        except Exception:
            raise RuntimeError("structured_completion: generation failed and schema has no defaults.")

    try:
        data = json.loads(response_text)
        return schema(**data)
    except (json.JSONDecodeError, Exception) as e:
        logger.warning(f"[LLM] Could not parse JSON response: {str(response_text)[:200]}, Error: {e}")
        try:
            return schema()
        except Exception:
            raise RuntimeError("structured_completion: invalid JSON and schema has no defaults.")


# ── Runner helper ─────────────────────────────────────────────────────────────

class Runner:
    def __init__(self, agent_name: str, system_prompt: str):
        self.agent_name = agent_name
        self.system_prompt = system_prompt

    async def run(
        self,
        user_message: str,
        schema: Type[BaseModel] | None = None,
        trace_id: str | None = None,
        extra_context: dict | None = None,
        max_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> Any:
        tid = trace_id or gen_trace_id()
        logger.info(f"[{self.agent_name}] Running | trace={tid}")

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message},
        ]

        with custom_span(self.agent_name, tid):
            if schema:
                result = await structured_completion(messages, schema, max_tokens=max_tokens)
            else:
                result = await chat_completion(messages, max_tokens=max_tokens)

        logger.info(f"[{self.agent_name}] Completed | trace={tid}")
        return result
