
## How retrieve() ranks prior experiences
- Chose: points for same room type (3), shared objects (2), shared mission words (1), plus a threshold.
- Why: simple to explain; the threshold stops the garage question returning junk.
- Considered and rejected: BM25, because 22 examples are too few to need it.

## Rule: mission words alone can't make a match
- Chose: drop any note where room and objects both score 0.
- Why: a long shared mission can score 6 on its own (e.g. exp_014), passing the cut-off of 5
  even when the room and objects are unrelated.
- Considered and rejected: just raising the cut-off, because that would also drop good weak matches.

## Known issue: threshold off also turns off the mission-only rule
- Chose: leave it for now.
- Why: REQUIRE_NON_MISSION_MATCH only runs when RETRIEVE_THRESHOLD is on. It only matters if
  the threshold is switched off.
- Considered and rejected: fixing it now, because the threshold stays on for the demos.

## Door beliefs: keep the history, newest wins
- Chose: one belief per move, keyed by room + direction (e.g. "door N of L1"). Success = open,
  door_locked = locked. A newer belief that disagrees marks the older one "contradicted"
  and both list each other as counterexamples.
- Why: doors can change during a run (L1 north: locked at step 2, open at step 6, locked at
  step 9). Keeping old beliefs shows the history; the newest "known" one is the current state.
- Considered and rejected: overwriting the old belief, because the history would be lost
  and we couldn't explain why the robot changed its mind.

## Belief confidence values
- Chose: door 1.0, object seen clearly 0.9, object partly hidden 0.5, object glimpsed
  through a doorway 0.6. Stored as named settings at the top of memory.py.
- Why: walking through (or bumping into) a door is direct proof. Glimpses are seen from far away,
  so they're less certain.
- Considered and rejected: one confidence for everything, because it hides how sure each fact is.

## Route = successful moves only
- Chose: the route starts at the first room and adds "arrived_at" only for successful moves.
- Why: a failed move doesn't take the robot anywhere, and EXPLORE only looks around.
  RETURN can only use doorways the robot actually walked through, so the route must hold only real walks.
- Considered and rejected: adding every step, because failed moves would put rooms in the route
  that the robot never reached.

## last_seen_at returns the step and what was seen
- Chose: return {"room", "step", "last_observation"} instead of just a step number.
  The observation comes only from steps that STARTED in that room.
- Why: demo 2 must show the new observation. An event's "observed" list describes the
  starting room, so a step that only arrives in a room says nothing about what's in it.
- Considered and rejected: returning only the step, because it can't show what was seen.

## Failures stay in the results
- Chose: notes with outcome "failure" are ranked like any other and keep their outcome.
- Why: a failure is a warning (exp_013: a green cup on a shelf was a distractor).
- Considered and rejected: returning only successes, because the robot would lose its warnings.

## Equal scores keep file order
- Chose: equal scores are not re-ordered; they keep the order of prior_experiences.json.
- Why: simplest behaviour.
- Known weakness: which tied note makes the top 3 depends on file order. This pushed exp_010 to rank 4.

## Known limitation: one door, two names
- Chose: keep doors keyed by room + direction, as the brief says.
- Why: linking both sides of a door (N of L1 = S of L4) needs guessing which rooms connect.
- Considered and rejected: linking them now. Result: in run 2 memory says S of L4 is open (step 8)
  and N of L1 is locked (step 9), though they are the same door.

## What counts as a conflict
- Chose: a prior note that moved in direction X disagrees with this run's newest belief about door X of
  the current room ("worked" vs "locked", either way round). Each conflict names the prior id, its house,
  what it says, the diary step, what that says, and which is newer.
- Why: the brief asks that someone can find the exact prior record and current failure that disagree.
- Considered and rejected: a plain "memory conflict" message. A note that agrees (exp_009) is support.

## Conflict checking looks wider than "prior"
- Chose: conflicts are checked against up to 10 matches above the threshold (CONFLICT_CHECK_K = 10);
  prior still shows the top 3.
- Why: exp_010 tied at 7, ranked 4th, and a real conflict was missed (notes/before_fix_demo4.json).
- Considered and rejected: showing 10 notes in prior, because the useful hints get harder to read.

## Unknowns
- Chose: untried exits = directions seen in glimpses (or the exits list) minus directions tried from this
  room, each "unknown" with what was glimpsed. The exit opposite to how the robot entered is "inferred".
- Why: an untried doorway is a question, not a wall.
- Considered and rejected: treating untried exits as blocked.

## What goes in current_run
- Chose: beliefs about this room only, contradicted ones included, plus objects seen or glimpsed here.
- Why: the decision-maker needs this room's facts and their history.
- Considered and rejected: every belief from the run, because most of it is irrelevant here.

## Lessons are found by scanning, not typed in
- Chose: each lesson names only its cue (KITCHEN_CUES: fridge, stove, sink; or cup + saucer); supporting
  notes and counterexamples are found by scanning prior_experiences.json.
- Why: hand-picked ids would not generalise to new notes.
- Considered and rejected: scanning lesson text, because "saucer" would also match exp_004's "no saucer".

## Count times seen, not notes
- Chose: support and counterexamples are counted with times_observed.
- Why: a note seen 5 times is stronger evidence. Counting notes, the kitchen cue has only 2 and fails
  min_support=3; counting times seen, it has 7.
- Considered and rejected: counting notes.

## "Mug" does not count as "cup"
- Chose: exact labels only, so exp_019 (mug + saucer) is not support for the cup lesson.
- Why: consistent with retrieve(), which also treats them as different words.
- Known limitation: synonyms are missed.

## Confidence formula for lessons
- Chose: (support + 1) / (support + against + 2).
- Why: starts at 0.5, moves toward the evidence, never reaches 1.0, and each counterexample pulls it down.
  Kitchen: 8/9 = 0.89. Cup: 6/8 = 0.75 (6/7 = 0.86 without the exp_014 counterexample).
- Considered and rejected: support / (support + against), because one note would give 100%.

## Strict counterexamples for the kitchen cue
- Chose: any note that saw a fridge, stove or sink without a confirmed kitchen counts against the lesson.
- Why: a careful lesson should be easy to weaken. None exist in the current data.
- Considered and rejected: ignoring unconfirmed sightings.

## Threshold and mission-only rule are separate switches
- Chose: RETRIEVE_THRESHOLD and REQUIRE_NON_MISSION_MATCH can each be switched off alone (fixed 26 Dec).
- Why: before, switching the threshold off silently switched the rule off too (garage returned 3 junk
  matches), so an ablation of one would really test both.
- Considered and rejected: leaving them linked, because the ablation would be misleading.