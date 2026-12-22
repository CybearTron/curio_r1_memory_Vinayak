# Decisions

Copy this to `DECISIONS.md`. Add an entry for each important technical decision.

## Example: how to rank prior examples (Memory)
- Chose: a weighted overlap score on room type, visible objects and mission.
- Why: easy to explain, and the threshold is easy to tune.
- Considered and rejected: BM25, because 22 examples are too few to need it.

## <your decision>
- Chose:
- Why:
- Considered and rejected:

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