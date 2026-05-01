"""Cache-health analysis. The healthy session has one cache_creation event
followed by many cache_read turns; an unhealthy one shows repeated creation
events that signal mid-session prefix invalidation.
"""

from __future__ import annotations

from typing import Iterable

from session_insight_miner.parser import assistant_turns, usage_of


def cache_health(messages: Iterable[dict]) -> dict:
    """Return creation_total, reads_total, read_ratio, and the count of
    invalidation events (turns past the first that re-paid the
    cache-creation surcharge with non-trivial bytes)."""
    creation_total = 0
    reads_total = 0
    invalidations = 0
    seen_creation = False
    for asst in assistant_turns(messages):
        usage = usage_of(asst)
        creation = usage["cache_creation_input_tokens"]
        reads = usage["cache_read_input_tokens"]
        creation_total += creation
        reads_total += reads
        if creation >= 1024:
            if seen_creation:
                invalidations += 1
            seen_creation = True
    denom = creation_total + reads_total
    read_ratio = (reads_total / denom) if denom > 0 else 0.0
    return {
        "creation_total": creation_total,
        "reads_total": reads_total,
        "read_ratio": round(read_ratio, 4),
        "invalidations": invalidations,
    }
