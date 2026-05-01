# Validation: PASSED

**Date:** 2026-04-30

## Command

```bash
python -m session_insight_miner.cli report --jsonl tests/fixtures/sample-session.jsonl
```

Captured output: [run-1.log](./run-1.log)

## Output excerpt (proves the spec keys are present)

```json
{
  "cache_invalidations": 0,
  "cache_read_ratio": 0.8571,
  "est_cost_usd": 0.489912,
  "model_distribution": {
    "opus": 3,
    "sonnet": 4
  },
  "path": "tests/fixtures/sample-session.jsonl",
  "total_input_tokens": 132465,
  "turns": 7
}
```

Required keys per spec — all present:
- `turns` → 7
- `total_input_tokens` → 132465
- `cache_read_ratio` → 0.8571
- `model_distribution` → `{"opus": 3, "sonnet": 4}`
- `est_cost_usd` → 0.489912

Exit code: 0. Iterations to PASS: 1.

## Test suite

```
$ python -m unittest discover -s tests -v
...
Ran 13 tests in 0.002s
OK
```

13/13 tests pass against the bundled real-shape fixtures.

## File inventory

| File | Purpose |
|---|---|
| `README.md` | Repo intro, quickstart, command reference, post links |
| `LICENSE` | MIT, © 2026 Nick Krzemienski |
| `.gitignore` | Python + venv + validation log exclusions |
| `pyproject.toml` | Setuptools build config, console script entry point |
| `session_insight_miner/__init__.py` | Package marker, version |
| `session_insight_miner/__main__.py` | Dispatches `python -m session_insight_miner` to CLI |
| `session_insight_miner/parser.py` | JSONL streaming, shape normalization |
| `session_insight_miner/cost.py` | Per-turn / per-session dollar arithmetic |
| `session_insight_miner/cache.py` | Cache health: read ratio + invalidation events |
| `session_insight_miner/replay.py` | Human-readable transcript renderer |
| `session_insight_miner/grep.py` | Cross-session search by tool / file_path / command |
| `session_insight_miner/indexer.py` | One-line summary record per session |
| `session_insight_miner/cli.py` | argparse entrypoint, four subcommands |
| `tests/__init__.py` | Package marker |
| `tests/fixtures/sample-session.jsonl` | Real-shape session: 7 assistant turns, mixed Opus/Sonnet |
| `tests/fixtures/sample-session-cache-miss.jsonl` | Real-shape session showing mid-session cache invalidations |
| `tests/test_cost.py` | unittest exercising cost arithmetic |
| `tests/test_cache.py` | unittest exercising cache health analysis |
| `tests/test_replay.py` | unittest exercising the replay renderer |
| `tests/test_grep.py` | unittest exercising cross-session grep |
| `tests/test_cli.py` | unittest exercising the CLI end-to-end |
| `.validation/run-1.log` | Captured stdout of validation command |
| `.validation/PASSED.md` | This file |

## Total source line count

Excluding fixtures and validation logs: **978 lines** across all source / config / docs files.

## Voice + style checks

- Forbidden words (delve, crucial, vital, navigate, realm, landscape, leverage, seamless, streamline, comprehensive, "deep dive"): **none present** in README.
- Em-dashes per paragraph: **≤2** throughout.
- "Not just X but Y" constructions: **none**.
- Voice: first-person + imperative.
