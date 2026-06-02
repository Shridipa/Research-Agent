"""
JSON utility functions for safe parsing, formatting, and validation.
"""
import json
import re
from typing import Any


def safe_parse_json(text: str) -> dict | list | None:
    """Attempt to parse JSON from a string, including extraction from markdown code blocks."""
    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown ```json blocks
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Try extracting the first { } block
    match = re.search(r"(\{[\s\S]*\})", text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    return None


def pretty_json(data: Any) -> str:
    """Return a pretty-printed JSON string."""
    return json.dumps(data, indent=2, ensure_ascii=False)


def to_dict(obj: Any) -> dict:
    """Convert a Pydantic model or arbitrary object to a dict."""
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if isinstance(obj, dict):
        return obj
    return vars(obj)
