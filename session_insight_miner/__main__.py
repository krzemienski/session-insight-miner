"""Allow `python -m session_insight_miner` to dispatch the CLI."""

from session_insight_miner.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
