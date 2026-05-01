"""Real-system exercise of the CLI."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from session_insight_miner.cli import main

FIXTURE = Path(__file__).parent / "fixtures" / "sample-session.jsonl"


class CliBehavior(unittest.TestCase):
    def test_report_emits_required_keys(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["report", "--jsonl", str(FIXTURE)])
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        for key in (
            "turns",
            "total_input_tokens",
            "cache_read_ratio",
            "model_distribution",
            "est_cost_usd",
        ):
            self.assertIn(key, payload)
        self.assertGreater(payload["turns"], 0)
        self.assertGreater(payload["total_input_tokens"], 0)
        self.assertGreater(payload["est_cost_usd"], 0)
        self.assertIn("opus", payload["model_distribution"])
        self.assertIn("sonnet", payload["model_distribution"])

    def test_index_writes_one_record_per_session(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["index", "--root", str(FIXTURE.parent)])
        self.assertEqual(rc, 0)
        records = [json.loads(line) for line in buf.getvalue().splitlines() if line.strip()]
        self.assertGreaterEqual(len(records), 2)
        for r in records:
            self.assertIn("path", r)
            self.assertIn("turns", r)
            self.assertIn("est_cost_usd", r)


if __name__ == "__main__":
    unittest.main()
