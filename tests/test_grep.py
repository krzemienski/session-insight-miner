"""Real-system exercise of cross-session grep."""

from __future__ import annotations

import unittest
from pathlib import Path

from session_insight_miner.grep import grep_sessions, iter_sessions

FIXTURE_DIR = Path(__file__).parent / "fixtures"


class GrepBehavior(unittest.TestCase):
    def test_iter_sessions_walks_directory(self) -> None:
        sessions = list(iter_sessions([FIXTURE_DIR]))
        self.assertGreaterEqual(len(sessions), 2)
        self.assertTrue(all(s.suffix == ".jsonl" for s in sessions))

    def test_grep_by_tool_name_finds_bash_calls(self) -> None:
        hits = grep_sessions(iter_sessions([FIXTURE_DIR]), tool="^Bash$")
        self.assertGreaterEqual(len(hits), 2)
        for h in hits:
            self.assertEqual(h.tool, "Bash")

    def test_grep_by_file_path_substring(self) -> None:
        hits = grep_sessions(
            iter_sessions([FIXTURE_DIR]),
            file_path="auth/middleware.ts",
        )
        self.assertGreaterEqual(len(hits), 2)
        self.assertTrue(all("auth/middleware.ts" in h.snippet for h in hits))

    def test_grep_by_command_regex(self) -> None:
        hits = grep_sessions(
            iter_sessions([FIXTURE_DIR]),
            command=r"npm\s+run\s+typecheck",
        )
        self.assertEqual(len(hits), 1)
        self.assertIn("typecheck", hits[0].snippet)


if __name__ == "__main__":
    unittest.main()
