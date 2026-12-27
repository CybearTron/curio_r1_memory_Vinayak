# Curio Round 1 — Track 1: Agent memory

All code is in `round1/track1_memory/starter/memory.py`. All 8 demos return `ok`, 6/6 of my own tests pass,
and `python tests/metrics.py` reproduces every number below.

## 1. Design: two memory layers

| layer | stored in | what it holds | changes during a run? |
|---|---|---|---|
| **Prior** | `self.prior` | the 22 notes from earlier houses, exactly as loaded | no, read-only |
| **Current run** | `self.events` | every event in order: the raw diary, append-only | grows |
| | `self.beliefs` | `Belief` records built from events, each with `source` (`step:N`), `observed_at`, `confidence`, `status`, `kind`, `persistence` | grows; old beliefs get re-labelled, never deleted |

The layers never merge. `get_context()` returns them as separate lists (`prior`, `current_run`), and
`conflicts` links them by naming one exact prior id and one exact diary step.

**From event to beliefs.** Each event can add three kinds of belief:
- an object seen in the room the step started in (confidence 0.9, or 0.5 if partly hidden)
- an object glimpsed through a doorway after `EXPLORE` (0.6)
- for a move, a door belief keyed by room + direction (`door N of L1 is open|locked`, 1.0)

Door beliefs are `temporary`. Lessons from `consolidate()` are `persistent` and `inferred`.

**A door that changes.** When a new door belief disagrees with an older one, the older one becomes
`contradicted`, and both list each other in `counterexamples`. In `current_run_door_changes.jsonl` the
north door of L1 goes:

| step | belief | status now |
|---|---|---|
| 2 | locked | contradicted (by step 6) |
| 6 | open | contradicted (by steps 2 and 9) |
| 9 | locked | **known: current state** |

**The event that replaced the current belief is step 9.** It replaced step 6, which had replaced step 2.

**Unknowns.** An exit seen in a glimpse but never tried from this room is `unknown`, with what was glimpsed
through it (e.g. door E of L1: counter, fridge, sink). It is never treated as blocked. The exit opposite to
the way the robot came in is `inferred` to lead back (door S of L1 → L0).

## 2. How a match is ranked

`retrieve(situation, k=3)` scores every prior note:

- **same room type:** 3 points
- **each shared visible object:** 2 points (objects glimpsed through doorways count as seen)
- **each shared mission word:** 1 point (small words such as "the", "to" are ignored)

Two filters then apply, each with its own switch:
- `RETRIEVE_THRESHOLD = 5` drops weak matches.
- `REQUIRE_NON_MISSION_MATCH` drops notes where only mission words match.

Results are sorted high to low, ties keep file order, and failures are kept because they are warnings.
For `q1_retrieve` the top 3 are `exp_003` (11), `exp_013` (9, a failure: the shelf cup was a distractor)
and `exp_019` (7). For the garage (`q5_unknown`) the best score is 2, so the result is `[]`.

**Conflicts** compare each retrieved note that made a move with this run's newest belief about the same
door in the current room, both ways ("worked" vs "locked", or "failed" vs "open"). They look at up to 10
retrieved notes (`CONFLICT_CHECK_K`), while `prior` shows only the top 3. Each conflict names the prior id,
its house, what it says, the diary step, what that says, and which is newer (always the current run).

**Consolidation** finds evidence by scanning; the rule names only the cue. Support and counterexamples are
counted in `times_observed`, and confidence = (support + 1) / (support + against + 2).

| lesson | support | against | confidence |
|---|---|---|---|
| a fridge, stove or sink means a kitchen | `exp_002` (3), `exp_022` (4) | none | 8/9 = 0.89 |
| a cup next to a saucer is in the dining room | `exp_003` (5) | `exp_014` (1, kitchen) | 6/8 = 0.75 |

Without the `exp_014` counterexample the cup lesson would be 6/7 = 0.86. That is how one counterexample
lowers confidence without being deleted.

## 3. Results

- **Demos:** 8/8 `ok`.
- **Own tests** (`tests/test_memory.py`): 6/6 pass.
  - q2 and q4 rankings
  - a door that changes three times (locked → open → locked → open)
  - empty memory doesn't crash
  - the `exp_010` regression
  - a bathroom case that must return nothing

**Retrieval metrics and ablation** (`python tests/metrics.py`). The answer sheet is: q1 → `exp_003`,
q2 → `exp_022`, q3 → `exp_001`, q4 → `exp_008` first; q5 (garage) and my bathroom/toothbrush case should
return nothing.

| setting | supplied: right first | supplied: in top 3 | supplied: nothing right | own: nothing right |
|---|---|---|---|---|
| normal | 4/4 | 4/4 | 1/1 | 1/1 |
| threshold off | 4/4 | 4/4 | 1/1 | 1/1 |
| mission-only rule off | 4/4 | 4/4 | 1/1 | 1/1 |
| threshold **and** rule off | 4/4 | 4/4 | **0/1** | **0/1** |
| glimpses off | **3/4** | **3/4** | 1/1 | 1/1 |

**What the ablation shows:**
- **Turning off one filter changes nothing.** The filters only remove matches, and the empty cases score
  at most 2, so either filter alone blocks them. Removing **both** lets in three junk matches
  (`exp_001`, `exp_002`, `exp_003`, all scoring 2 on "find cup").
- **Counting glimpses is the only feature whose removal hurts ranking.** Without the glimpsed fridge and
  stove, `exp_022` scores 5, ties with three hallway notes that come earlier in the file, and drops out of
  the top 3 for q2.

## 4. Where it fails

| # | input | what it did | what it should do | why | fixed? |
|---|---|---|---|---|---|
| 1 | `q3_conflict` in L1, run 1 | listed only `exp_001` vs `step:4` (`notes/before_fix_demo4.json`) | also `exp_010` (house_B: "north door was open on a later day") vs `step:4` | conflicts were checked against the top 3 only; `exp_010` tied at 7 and ranked 4th by file order | **yes**: `CONFLICT_CHECK_K = 10`, guarded by a regression test |
| 2 | garage (`q5_unknown`) with `RETRIEVE_THRESHOLD = None` | returned `exp_001`, `exp_002`, `exp_003` (score 2, mission words only) | `[]`, because the mission-only rule was still on | the rule ran only inside the threshold check, so one switch silently turned off two features | **yes**: separate switches, so the ablation tests one thing at a time |
| 3 | made-up case: L0 as a hallway with a sign, mission "do not enter kitchen", run 1 | conflict: `exp_012` "MOVE N → failure" vs `step:2` "door N of L0 is open" | no conflict | `exp_012` failed because of a misleading KITCHEN sign, not a locked door; conflicts read every failed move as a door failure | no |
| 4 | `current_run_door_changes.jsonl` | `door S of L4 is open` (step 8) and `door N of L1 is locked` (step 9), both `known` | one door with one current state: locked | doors are keyed by room + direction, so the two sides of one physical door are stored as two doors | no (**the limitation**) |

**Smaller limitations:**
- Labels must match exactly, so `exp_019` ("mug" + saucer) doesn't count as cup support.
- Saucers mentioned only in lesson text (`exp_013`, `exp_008`) are missed by consolidation.
- Each visit adds another "plant seen in L1" belief, so `current_run` is noisy.

## 5. What I would try next

1. **Link both sides of a door.** A successful move L1 →N→ L4 also proves door S of L4, so update both
   keys (fixes failure 4).
2. **Count only real door failures as conflicts.** Use tags such as `blocked` or the lesson text instead of
   `outcome == "failure"` (fixes failure 3).
3. **Break ties by evidence.** Use `times_observed` or `last_seen` instead of file order.
4. **Add synonyms** (mug → cup) to retrieval and consolidation together, so they stay consistent.
5. **Compare against BM25** on the same answer sheet (optional stretch). Also add more of my own
   "should find" cases; right now my own cases only test "nothing relevant".

## Interface notes

No functions were renamed and no fields removed. Changes:
- `get_context()["prior"]` entries are `{"experience": ..., "score": ...}`.
- Conflict and unknown entries carry extra fields (`environment`, `newer`, `glimpsed`, `leads_to`).
- `last_seen_at()` returns `{"room", "step", "last_observation"}`.
