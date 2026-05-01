"""Real-system exercise of cache_health using both fixtures."""

from __future__ import annotations

import unittest
from pathlib import Path

from session_insight_miner.cache import cache_health
from session_insight_miner.parser import iter_lines

FIXTURE_HEALTHY = Path(__file__).parent / "fixtures" / "sample-session.jsonl"
FIXTURE_INVALIDATING = Path(__file__).parent / "fixtures" / "sample-session-cache-miss.jsonl"


class CacheBehavior(unittest.TestCase):
    def test_healthy_session_has_high_read_ratio(self) -> None:
        report = cache_health(iter_lines(FIXTURE_HEALTHY))
        self.assertGreater(report["reads_total"], 0)
        self.assertGreater(report["read_ratio"], 0.80)
        self.assertEqual(report["invalidations"], 0)

    def test_invalidating_session_records_invalidation_events(self) -> None:
        report = cache_health(iter_lines(FIXTURE_INVALIDATING))
        self.assertGreaterEqual(report["invalidations"], 2)
        self.assertGreater(report["creation_total"], 0)


if __name__ == "__main__":
    unittest.main()
