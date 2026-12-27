# Agent setup

## Tools
- Agent and model: Claude Code (Anthropic), model Claude Opus 5.5 (`claude-opus-5-5`)
- Editor and extensions: Visual Studio Code with the Claude Code extension
- Python version: 3.13.3 (Windows 11)
- Packages used: pillow 12.3.0, pytest 9.2.0 (only the standard library in `memory.py`)

## Recreate the environment
Exact commands, from a fresh clone:

```bash
git clone https://github.com/CybearTron/curio_r1_memory_Vinayak.git
cd curio_r1_memory_Vinayak
python -m pip install -r requirements.txt

# run the 8 demos (writes JSON files to round1/track1_memory/outputs/)
cd round1/track1_memory
python starter/run_demos.py
cd ../..

# run the tests (6 tests)
python -m pytest tests/ -q

# run the retrieval metrics and ablation table
python tests/metrics.py
```

## Agent instructions and config
List every system instruction, rules file and config file the agent used, with its path.
Keep each file where the agent reads it.

| file | what it tells the agent |
|---|---|
| `CLAUDE.md` (repo root) | My rules for the agent: explain in plain words, do one small thing at a time, never open `layouts/`, run the demos after every change and show the result, and say what changed and why in 3 lines. Claude Code loads it automatically. |
| `C:\Users\[REDACTED]\.claude\projects\<project>\memory\MEMORY.md` | Claude Code's auto-memory index for this project, loaded at the start of each session. It has one line, pointing to the file below. |
| `C:\Users\[REDACTED]\.claude\projects\<project>\memory\log-exports-separate-files.md` | A rule saved after the agent overwrote an old log export: every chat export goes in a new file in `agent/logs/`, and old exports are never changed. |
| Claude Code built-in system prompt | Claude Code's default instructions from Anthropic. I did not change them. |

No other config was used: there is no `.claude/settings.json` in the project, no custom hooks, and no MCP servers were used for the code.

## Logs
Raw chat logs (Claude Code session JSONL) are in `agent/logs/`, one file per export:

| file | what happened in it |
|---|---|
| `2026-12-21_setup.jsonl` | Setup, rules file, reading the task |
| `2026-12-23_retrieve_and_run_memory.jsonl` | `retrieve()` and the run-memory functions (task 1 and 2) |
| `2026-12-26_context_consolidate_tests.jsonl` | `get_context()`, the exp_010 fix, `consolidate()`, tests, metrics |
| `2026-12-27_writeup_readme_setup.jsonl` | Metrics and ablation, writeup, SETUP, README, final clean-up |

Failed attempts are kept. My email, Windows username and college domain are replaced with `[REDACTED]`. Nothing else was changed.

## Screen recording
Link (about 5-10 minutes, fast-forwarded or highlighted, briefly narrated): [fill in]
