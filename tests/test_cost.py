"""Real-system exercise of cost arithmetic. No mocks — real fixtures, real
dollar math against the documented rate table."""

from __future__ import annotations

import unittest
from pathlib import Path

from session_insight_miner.cost import COST, model_family, session_cost, turn_cost
from session_insight_miner.parser import iter_lines

FIXTURE = Path(__file__).parent / "fixtures" / "sample-session.jsonl"


class CostBehavior(unittest.TestCase):
    def test_model_family_resolves_versioned_ids(self) -> None:
        self.assertEqual(model_family("claude-opus-4-7"), "opus")
        self.assertEqual(model_family("claude-sonnet-4-6"), "sonnet")
        self.assertEqual(model_family("claude-haiku-4-5-20251001"), "haiku")
        self.assertEqual(model_family("unknown"), "sonnet")
        self.assertEqual(model_family(""), "sonnet")

    def test_turn_cost_matches_hand_computation(self) -> None:
        usage = {
            "input_tokens": 4,
            "cache_creation_input_tokens": 41228,
            "cache_read_input_tokens": 0,
            "output_tokens": 387,
        }
        actual = turn_cost("claude-opus-4-7", usage)
        rates = COST["opus"]
        expected = (
            4 * rates["input"]
            + 41228 * rates["cache_create"]
            + 0 * rates["cache_read"]
            + 387 * rates["output"]
        )
        self.assertAlmostEqual(actual, expected, places=8)
        self.assertGreater(actual, 0.70)
        self.assertLess(actual, 0.85)

    def test_session_cost_aggregates_real_fixture(self) -> None:
        messages = list(iter_lines(FIXTURE))
        cost = session_cost(messages)
        self.assertGreater(cost, 0.0)
        self.assertLess(cost, 5.0)


if __name__ == "__main__":
    unittest.main()
