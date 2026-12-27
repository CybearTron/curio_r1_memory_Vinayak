# Curio Round 1: Track 1 (Memory)

My submission for Curio Round 1, **Track 1: Memory**. All the work is in
`round1/track1_memory/starter/memory.py`. It stores what the robot saw before (prior notes) and what it sees
now (current run), finds relevant old notes, spots when old and new disagree, and learns lessons
from many notes.

**Screen recording:** [fill in link]

## Requirements
- Python 3.13.3 (3.10+ should work)
- `pillow` (the kit needs it) and `pytest` (for the tests). `memory.py` uses only the standard library.

## Install
From a fresh clone:

```bash
git clone https://github.com/CybearTron/curio_r1_memory_Vinayak.git
cd curio_r1_memory_Vinayak
python -m pip install -r requirements.txt
```

## Run
**Working directory:** the repository root, unless a line says `cd`.

```bash
# 1. the 8 demos: must be run from round1/track1_memory
cd round1/track1_memory
python starter/run_demos.py          # prints 8 lines, all "ok"; writes outputs/demo_*.json
cd ../..

# 2. my tests (6 tests)
python -m pytest tests/ -q

# 3. retrieval numbers and the ablation table (5 settings)
python tests/metrics.py
```

Expected result: 8/8 demos `ok`, 6/6 tests pass. With normal settings, `metrics.py` gets the right
note first in 4/4 supplied cases, and the "nothing relevant" cases return nothing.

## What is where
| path | what it is |
|---|---|
| `round1/track1_memory/starter/memory.py` | My code: `retrieve`, the current-run diary, `get_context`, `consolidate` |
| `round1/track1_memory/outputs/demo_*.json` | Demo outputs made by my code |
| `round1/track1_memory/notes/before_fix_demo4.json` | Demo 4 output saved before the conflict fix (evidence) |
| `tests/test_memory.py` | 6 pytest tests, including one I wrote by hand |
| `tests/metrics.py` | Answer sheet, retrieval numbers and the ablation table |
| `writeup.md` | Design, results, ablation, failures, what next |
| `DEVLOG.md`, `DECISIONS.md` | What I did each day, and why I chose each rule |
| `AI_USE.md` | How I used AI |
| `agent/SETUP.md`, `agent/logs/`, `CLAUDE.md` | Agent setup, raw chat logs, the agent's rules file |

I did not change `run_demos.py` or any data file, and nothing reads `layouts/`.

## Interface changes
No functions were renamed and no fields were removed. Small additions:
- `get_context()["prior"]` entries are `{"experience": ..., "score": ...}`.
- Conflict and unknown entries carry extra fields (`environment`, `newer`, `glimpsed`, `leads_to`).
- `last_seen_at()` returns `{"room", "step", "last_observation"}`, or `None` if never seen.
- Settings at the top of `memory.py` (`RETRIEVE_THRESHOLD`, `REQUIRE_NON_MISSION_MATCH`,
  `COUNT_GLIMPSES`, `CONFLICT_CHECK_K`) can be switched for the ablation. Defaults give the results above.

## What is incomplete
- **One door, two names.** "S of L4" and "N of L1" can be the same door, but the code treats them as
  different doors, so it can hold an "open" and a "locked" belief for one door at the same time.
- **False conflicts.** An old note that failed for another reason (for example a sign) can still be
  shown as a door conflict (exp_012 example in `writeup.md`).
- **No synonyms.** "mug" does not count as "cup", in retrieval or in lessons.
- Only a few of my own test cases. More are listed in `writeup.md` under "What next".

## The original kit
This repo started from the Curio recruitment kit. Kit files (`curio_env/`, `run_agent.py`,
`smoke_test.py`, `docs/`, the other tracks' folders) are unchanged, except `requirements.txt`
(I added pytest). `docs/interface_contract.md` describes the shared formats.
