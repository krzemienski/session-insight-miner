"""JSONL session parser. Streams a Claude Code session file line-by-line
and yields typed turn dicts with a stable shape regardless of inline
tool_use / tool_result content.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator


def iter_lines(jsonl_path: Path) -> Iterator[dict]:
    """Yield one parsed JSON object per non-empty line.

    Skips blank lines. Raises ValueError on malformed JSON with the
    line number included so the caller can pinpoint a corrupted entry.
    """
    with jsonl_path.open("r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                yield json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{jsonl_path}:{lineno}: malformed JSON ({exc.msg})"
                ) from exc


def assistant_turns(messages: Iterable[dict]) -> Iterator[dict]:
    """Yield every assistant message envelope from a session stream."""
    for msg in messages:
        if msg.get("type") == "assistant":
            yield msg


def user_turns(messages: Iterable[dict]) -> Iterator[dict]:
    """Yield every user message envelope from a session stream."""
    for msg in messages:
        if msg.get("type") == "user":
            yield msg


def usage_of(assistant_msg: dict) -> dict:
    """Return the usage dict for an assistant turn with all four token
    fields populated to integers (defaulting to 0 when absent)."""
    raw = (assistant_msg.get("message") or {}).get("usage") or {}
    return {
        "input_tokens": int(raw.get("input_tokens", 0)),
        "cache_creation_input_tokens": int(raw.get("cache_creation_input_tokens", 0)),
        "cache_read_input_tokens": int(raw.get("cache_read_input_tokens", 0)),
        "output_tokens": int(raw.get("output_tokens", 0)),
    }


def model_of(assistant_msg: dict) -> str:
    """Return the model identifier on an assistant turn, or 'unknown'."""
    return (assistant_msg.get("message") or {}).get("model") or "unknown"


def tool_calls(assistant_msg: dict) -> list[dict]:
    """Yield the tool_use blocks embedded in an assistant content array."""
    content = (assistant_msg.get("message") or {}).get("content") or []
    if not isinstance(content, list):
        return []
    return [c for c in content if isinstance(c, dict) and c.get("type") == "tool_use"]


def tool_results(user_msg: dict) -> list[dict]:
    """Yield the tool_result blocks embedded in a user continuation message."""
    content = (user_msg.get("message") or {}).get("content")
    if not isinstance(content, list):
        return []
    return [c for c in content if isinstance(c, dict) and c.get("type") == "tool_result"]
