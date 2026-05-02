# Session Insight Miner

> Python pipeline mining 696MB of Claude session logs into structured insights.

Live site: [withagents.dev/posts/post-09-session-mining](https://withagents.dev/posts/post-09-session-mining)
Field journal entry: [withagents.dev/posts/post-09-session-mining](https://withagents.dev/posts/post-09-session-mining)

---


A Python CLI that walks `~/.claude/projects/` JSONL session files and produces per-session cost, cache, and usage reports. Also replays sessions as human-readable transcripts and greps the corpus for tool calls, file edits, and shell commands.

## Why this exists

I wrote this because the per-session bill from `claude-opus-4-7` started showing up at the bottom of every JSONL message envelope and nobody was reading it. The fields are right there on every assistant turn: `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`, `model`. Multiply by published Anthropic rates and you get the actual dollar cost of every turn — including the ones where you blew the prompt cache by hand-editing `CLAUDE.md` mid-session.

Read the full writeup: [The Economics of a Session](https://withagents.dev/posts/post-21-economics-of-a-session). The companion post on treating sessions as forensic artifacts is [The Session Is the Artifact](https://withagents.dev/posts/post-27-session-as-artifact).

This repo implements the cost arithmetic, cache-health detector, replay tool, and corpus grep described in those posts. It runs against real JSONL files. It does not mock the data.

## Install

Requires Python 3.10+. No third-party dependencies.

```bash
git clone https://github.com/krzemienski/session-insight-miner
cd session-insight-miner
pip install -e .
```

Or run without installing:

```bash
git clone https://github.com/krzemienski/session-insight-miner
cd session-insight-miner
python -m session_insight_miner --help
```

## Quickstart

The canonical example points at the bundled fixture so you can see the shape of the output before pointing it at your own corpus:

```bash
python -m session_insight_miner.cli report --jsonl tests/fixtures/sample-session.jsonl
```

Output:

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

Now point it at one of your own sessions:

```bash
python -m session_insight_miner.cli report \
  --jsonl ~/.claude/projects/-Users-you-Desktop-myproject/<session-id>.jsonl
```

## Commands

| Command | What it does |
|---|---|
| `report --jsonl PATH` | Emit a JSON summary of one session: turns, total input tokens, cache read ratio, model distribution, dollar cost. |
| `replay --jsonl PATH [--until N]` | Print the session as a human-readable transcript, one turn per line. `--until` stops after N turns. |
| `grep --root DIR ... [--tool RE] [--file-path SUB] [--command RE]` | Walk a corpus of session files and print hits. Filters compose with AND. |
| `index --root DIR ...` | Walk a corpus and emit one JSONL summary record per session — pipe into `jq` for ranking and rollups. |

Repeatable flags:

| Flag | Where | Notes |
|---|---|---|
| `--root` | `grep`, `index` | Pass once per directory. Each value can be a directory or a single `.jsonl` file. |
| `--tool` | `grep` | Regex matched against the tool name (`Bash`, `Read`, `Edit`). Case-insensitive. |
| `--file-path` | `grep` | Substring match against `file_path` in tool inputs. |
| `--command` | `grep` | Regex matched against shell `command` inputs. |
| `--until` | `replay` | Stop after N parsed lines. Useful for inspecting the prefix that led to a decision. |

## Real corpus walkthrough

```bash
# Top 10 most expensive sessions in your blog-series project
python -m session_insight_miner.cli index \
  --root ~/.claude/projects/-Users-you-Desktop-blog-series \
  | jq -s 'sort_by(-.est_cost_usd) | .[0:10]'

# Every Bash command run in the last 30 days, deduplicated
python -m session_insight_miner.cli grep \
  --root ~/.claude/projects \
  --tool '^Bash$' \
  | awk -F'\t' '{print $3}' | sort -u

# Find every session that touched src/auth/middleware.ts
python -m session_insight_miner.cli grep \
  --root ~/.claude/projects \
  --file-path src/auth/middleware.ts

# Replay one session up to turn 50 to see what the agent saw before deciding
python -m session_insight_miner.cli replay \
  --jsonl ~/.claude/projects/<proj>/<session>.jsonl \
  --until 50
```

## What gets measured

| Field | How it is computed |
|---|---|
| `turns` | Count of `type: "assistant"` lines. |
| `total_input_tokens` | Sum of `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` across assistant turns. |
| `cache_read_ratio` | `reads / (reads + creations)` — closer to 1.0 means a healthy cache; below 0.8 means you are paying creation surcharges too often. |
| `cache_invalidations` | Number of assistant turns past the first that re-paid cache creation with ≥1024 tokens — usually a skill loading mid-session or an edited `CLAUDE.md`. |
| `model_distribution` | Per-family turn count: `opus`, `sonnet`, `haiku`. Versioned IDs collapse to family. |
| `est_cost_usd` | Sum of `turn_cost(model, usage)` across every assistant turn, using published per-million-token rates. |

Rates live in `session_insight_miner/cost.py`. Edit them when Anthropic updates pricing.

## Repository layout

```
session_insight_miner/
  cli.py        argparse entrypoint dispatching the four subcommands
  cost.py       per-turn and per-session dollar arithmetic
  cache.py      cache_health: read ratio + invalidation events
  replay.py     human-readable transcript renderer
  grep.py       cross-session search by tool / file_path / command
  indexer.py    one-line summary record per session, JSONL output
  parser.py     JSONL streaming and shape normalization
tests/
  fixtures/     two real-shape session files (no synthesized fake data)
  test_*.py     unittest exercising the modules against the fixtures
.validation/
  run-1.log     captured output of the canonical validation command
  PASSED.md     evidence the validation gate passed
```

## Run the test suite

```bash
python -m unittest discover -s tests -v
```

The suite drives the real modules against the bundled fixtures. No mocks. No test doubles.

## License

MIT — see [LICENSE](./LICENSE).
