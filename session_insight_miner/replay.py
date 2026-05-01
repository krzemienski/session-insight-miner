"""Human-readable session replay. Streams a JSONL session and prints each
turn as a single line: timestamp + role + truncated content or tool call.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TextIO

from session_insight_miner.parser import iter_lines


def _truncate(value: str, limit: int) -> str:
    value = value.replace("\n", " ").strip()
    return value if len(value) <= limit else value[: limit - 1] + "…"


def replay_session(
    jsonl_path: Path,
    until_turn: int | None = None,
    limit: int = 200,
    out: TextIO | None = None,
) -> int:
    """Print every turn of a session in human-readable form. Returns the
    number of turns printed. Caller passes a stream to redirect output."""
    sink = out or sys.stdout
    printed = 0
    for i, msg in enumerate(iter_lines(jsonl_path)):
        if until_turn is not None and i >= until_turn:
            break
        ts = (msg.get("timestamp") or "")[:19]
        mtype = msg.get("type")
        if mtype == "summary":
            print(f"[{ts}] SUMMARY: {_truncate(msg.get('summary', ''), limit)}", file=sink)
            printed += 1
            continue
        envelope = msg.get("message") or {}
        content = envelope.get("content")
        if mtype == "user":
            if isinstance(content, str):
                print(f"[{ts}] USER: {_truncate(content, limit)}", file=sink)
                printed += 1
            elif isinstance(content, list):
                for c in content:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "tool_result":
                        body = c.get("content", "")
                        if isinstance(body, list):
                            body = " ".join(
                                str(b.get("text", "")) for b in body if isinstance(b, dict)
                            )
                        print(f"[{ts}] TOOL RESULT: {_truncate(str(body), limit)}", file=sink)
                        printed += 1
                    elif c.get("type") == "text":
                        print(f"[{ts}] USER: {_truncate(c.get('text', ''), limit)}", file=sink)
                        printed += 1
        elif mtype == "assistant":
            if isinstance(content, list):
                for c in content:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "text":
                        print(f"[{ts}] ASSISTANT: {_truncate(c.get('text', ''), limit)}", file=sink)
                        printed += 1
                    elif c.get("type") == "tool_use":
                        keys = list((c.get("input") or {}).keys())
                        name = c.get("name", "?")
                        print(f"[{ts}] TOOL CALL: {name}({keys})", file=sink)
                        printed += 1
    return printed
