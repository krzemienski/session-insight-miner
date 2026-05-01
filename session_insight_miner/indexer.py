"""Lightweight corpus indexer. For every session under one or more roots,
emit a one-line summary record (path, turns, models, total tokens, cost).
The output is JSONL so downstream tools can pipe it into jq.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator, TextIO

from session_insight_miner.cache import cache_health
from session_insight_miner.cost import session_cost
from session_insight_miner.grep import iter_sessions
from session_insight_miner.parser import (
    assistant_turns,
    iter_lines,
    model_of,
    usage_of,
)


def summarize(jsonl_path: Path) -> dict:
    """Return a one-record summary of the session at jsonl_path."""
    try:
        messages = list(iter_lines(jsonl_path))
    except (ValueError, OSError) as exc:
        return {"path": str(jsonl_path), "error": str(exc)}
    turns = 0
    input_tokens = 0
    output_tokens = 0
    models: dict[str, int] = {}
    for asst in assistant_turns(messages):
        turns += 1
        usage = usage_of(asst)
        input_tokens += (
            usage["input_tokens"]
            + usage["cache_creation_input_tokens"]
            + usage["cache_read_input_tokens"]
        )
        output_tokens += usage["output_tokens"]
        models[model_of(asst)] = models.get(model_of(asst), 0) + 1
    cache = cache_health(messages)
    return {
        "path": str(jsonl_path),
        "turns": turns,
        "total_input_tokens": input_tokens,
        "total_output_tokens": output_tokens,
        "models": models,
        "cache_read_ratio": cache["read_ratio"],
        "cache_invalidations": cache["invalidations"],
        "est_cost_usd": session_cost(messages),
    }


def build_index(roots: Iterable[Path]) -> Iterator[dict]:
    """Yield one summary record per discovered session file."""
    for jsonl in iter_sessions(roots):
        yield summarize(jsonl)


def write_index(roots: Iterable[Path], out: TextIO) -> int:
    """Write the index as JSONL to out. Returns number of records."""
    count = 0
    for record in build_index(roots):
        out.write(json.dumps(record, sort_keys=True))
        out.write("\n")
        count += 1
    return count
