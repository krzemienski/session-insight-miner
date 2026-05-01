"""Per-turn and per-session cost arithmetic over Anthropic published rates.

Mirrors `scripts/cost-model.py` from the post. Rates are USD per token,
derived from posted per-million-token prices. Unknown models fall back to
the Sonnet rate so a partially-classified session still yields a number.
"""

from __future__ import annotations

from typing import Iterable

from session_insight_miner.parser import assistant_turns, model_of, usage_of

COST: dict[str, dict[str, float]] = {
    "opus": {
        "input": 15.00 / 1_000_000,
        "cache_create": 18.75 / 1_000_000,
        "cache_read": 1.50 / 1_000_000,
        "output": 75.00 / 1_000_000,
    },
    "sonnet": {
        "input": 3.00 / 1_000_000,
        "cache_create": 3.75 / 1_000_000,
        "cache_read": 0.30 / 1_000_000,
        "output": 15.00 / 1_000_000,
    },
    "haiku": {
        "input": 0.80 / 1_000_000,
        "cache_create": 1.00 / 1_000_000,
        "cache_read": 0.08 / 1_000_000,
        "output": 4.00 / 1_000_000,
    },
}


def model_family(model_id: str) -> str:
    """Reduce a versioned model identifier (e.g. claude-opus-4-7) to a
    pricing family key. Unknown models map to 'sonnet' as a safe default."""
    lowered = (model_id or "").lower()
    if "opus" in lowered:
        return "opus"
    if "haiku" in lowered:
        return "haiku"
    if "sonnet" in lowered:
        return "sonnet"
    return "sonnet"


def turn_cost(model: str, usage: dict) -> float:
    """Compute the dollar cost of a single assistant turn given its model
    family key and a usage dict carrying the four token counts."""
    rates = COST.get(model_family(model), COST["sonnet"])
    return (
        usage.get("input_tokens", 0) * rates["input"]
        + usage.get("cache_creation_input_tokens", 0) * rates["cache_create"]
        + usage.get("cache_read_input_tokens", 0) * rates["cache_read"]
        + usage.get("output_tokens", 0) * rates["output"]
    )


def session_cost(messages: Iterable[dict]) -> float:
    """Sum turn_cost across every assistant turn in the session stream."""
    total = 0.0
    for asst in assistant_turns(messages):
        total += turn_cost(model_of(asst), usage_of(asst))
    return round(total, 6)
