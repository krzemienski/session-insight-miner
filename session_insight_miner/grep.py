"""Cross-session search. Walks a corpus of JSONL session files and finds
sessions matching tool-name, file-path, or shell-command patterns.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator

from session_insight_miner.parser import iter_lines, tool_calls


@dataclass(frozen=True)
class GrepHit:
    session: Path
    line_index: int
    tool: str
    snippet: str


def iter_sessions(roots: Iterable[Path]) -> Iterator[Path]:
    """Yield every *.jsonl file under each root directory."""
    for root in roots:
        if root.is_file() and root.suffix == ".jsonl":
            yield root
            continue
        if not root.is_dir():
            continue
        yield from sorted(root.rglob("*.jsonl"))


def grep_sessions(
    sessions: Iterable[Path],
    tool: str | None = None,
    file_path: str | None = None,
    command: str | None = None,
) -> list[GrepHit]:
    """Return hits where any of tool / file_path / command match.
    file_path matches as substring, command and tool as regex.
    """
    tool_re = re.compile(tool, re.IGNORECASE) if tool else None
    cmd_re = re.compile(command) if command else None
    hits: list[GrepHit] = []
    for session in sessions:
        try:
            messages = list(iter_lines(session))
        except (ValueError, OSError):
            continue
        for idx, msg in enumerate(messages):
            if msg.get("type") != "assistant":
                continue
            for call in tool_calls(msg):
                name = str(call.get("name") or "")
                if tool_re and not tool_re.search(name):
                    continue
                payload = call.get("input") or {}
                snippet = ""
                if file_path:
                    fp = str(payload.get("file_path") or payload.get("path") or "")
                    if file_path not in fp:
                        continue
                    snippet = fp
                if cmd_re:
                    cmd = str(payload.get("command") or "")
                    if not cmd_re.search(cmd):
                        continue
                    snippet = cmd
                if not snippet:
                    snippet = str(payload)[:120]
                hits.append(
                    GrepHit(
                        session=session,
                        line_index=idx,
                        tool=name,
                        snippet=snippet[:200],
                    )
                )
    return hits
