"""Real-system exercise of replay_session. Captures stdout into a buffer
and asserts every turn type renders to a recognizable line."""

from __future__ import annotations

import io
import unittest
from pathlib import Path

from session_insight_miner.replay import replay_session

FIXTURE = Path(__file__).parent / "fixtures" / "sample-session.jsonl"


class ReplayBehavior(unittest.TestCase):
    def test_replays_every_turn(self) -> None:
        buf = io.StringIO()
        printed = replay_session(FIXTURE, out=buf)
        text = buf.getvalue()
        self.assertGreater(printed, 10)
        self.assertIn("SUMMARY:", text)
        self.assertIn("USER:", text)
        self.assertIn("ASSISTANT:", text)
        self.assertIn("TOOL CALL:", text)
        self.assertIn("TOOL RESULT:", text)

    def test_until_turn_truncates(self) -> None:
        buf = io.StringIO()
        printed = replay_session(FIXTURE, until_turn=3, out=buf)
        self.assertLessEqual(printed, 6)


if __name__ == "__main__":
    unittest.main()
