"""Command-line entrypoint. Subcommands:

  report  --jsonl PATH                 — JSON summary of one session
  replay  --jsonl PATH [--until N]     — human-readable transcript
  grep    --root DIR ... [--tool ...]  — find sessions matching filters
  index   --root DIR ...               — JSONL summary record per session
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from session_insight_miner.cache import cache_health
from session_insight_miner.cost import session_cost, model_family
from session_insight_miner.grep import grep_sessions, iter_sessions
from session_insight_miner.indexer import write_index
from session_insight_miner.parser import (
    assistant_turns,
    iter_lines,
    model_of,
    usage_of,
)
from session_insight_miner.replay import replay_session


def _build_report(jsonl_path: Path) -> dict:
    messages = list(iter_lines(jsonl_path))
    turns = 0
    total_input = 0
    model_distribution: dict[str, int] = {}
    for asst in assistant_turns(messages):
        turns += 1
        usage = usage_of(asst)
        total_input += (
            usage["input_tokens"]
            + usage["cache_creation_input_tokens"]
            + usage["cache_read_input_tokens"]
        )
        family = model_family(model_of(asst))
        model_distribution[family] = model_distribution.get(family, 0) + 1
    cache = cache_health(messages)
    return {
        "path": str(jsonl_path),
        "turns": turns,
        "total_input_tokens": total_input,
        "cache_read_ratio": cache["read_ratio"],
        "cache_invalidations": cache["invalidations"],
        "model_distribution": model_distribution,
        "est_cost_usd": session_cost(messages),
    }


def _cmd_report(args: argparse.Namespace) -> int:
    path = Path(args.jsonl).expanduser()
    if not path.is_file():
        print(f"error: not a file: {path}", file=sys.stderr)
        return 2
    report = _build_report(path)
    json.dump(report, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


def _cmd_replay(args: argparse.Namespace) -> int:
    path = Path(args.jsonl).expanduser()
    if not path.is_file():
        print(f"error: not a file: {path}", file=sys.stderr)
        return 2
    printed = replay_session(path, until_turn=args.until, limit=args.limit)
    print(f"--- {printed} turn(s) printed ---", file=sys.stderr)
    return 0


def _cmd_grep(args: argparse.Namespace) -> int:
    roots = [Path(r).expanduser() for r in args.root]
    sessions = list(iter_sessions(roots))
    hits = grep_sessions(
        sessions,
        tool=args.tool,
        file_path=args.file_path,
        command=args.command,
    )
    for hit in hits:
        print(f"{hit.session}:{hit.line_index}\t{hit.tool}\t{hit.snippet}")
    print(f"--- {len(hits)} hit(s) across {len(sessions)} session(s) ---", file=sys.stderr)
    return 0 if hits or not (args.tool or args.file_path or args.command) else 1


def _cmd_index(args: argparse.Namespace) -> int:
    roots = [Path(r).expanduser() for r in args.root]
    count = write_index(roots, sys.stdout)
    print(f"--- indexed {count} session(s) ---", file=sys.stderr)
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="session-insight-miner",
        description="Walk Claude Code JSONL session files and surface cost / cache / replay insights.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_report = sub.add_parser("report", help="JSON summary of one session")
    p_report.add_argument("--jsonl", required=True, help="path to a session JSONL file")
    p_report.set_defaults(func=_cmd_report)

    p_replay = sub.add_parser("replay", help="human-readable transcript")
    p_replay.add_argument("--jsonl", required=True, help="path to a session JSONL file")
    p_replay.add_argument("--until", type=int, default=None, help="stop after N turns")
    p_replay.add_argument("--limit", type=int, default=200, help="per-line truncation length")
    p_replay.set_defaults(func=_cmd_replay)

    p_grep = sub.add_parser("grep", help="find sessions matching filters")
    p_grep.add_argument("--root", action="append", required=True, help="directory or file (repeatable)")
    p_grep.add_argument("--tool", help="regex against tool name (e.g. ^Bash$)")
    p_grep.add_argument("--file-path", dest="file_path", help="substring to match in file_path inputs")
    p_grep.add_argument("--command", help="regex against shell command inputs")
    p_grep.set_defaults(func=_cmd_grep)

    p_index = sub.add_parser("index", help="JSONL summary record per session")
    p_index.add_argument("--root", action="append", required=True, help="directory to walk (repeatable)")
    p_index.set_defaults(func=_cmd_index)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
