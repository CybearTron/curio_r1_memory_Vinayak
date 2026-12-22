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

## Rule: mission words alone can't make a match
- Chose: drop any note where room and objects both score 0.
- Why: a long shared mission can score 6 on its own (e.g. exp_014), passing the cut-off of 5
  even when the room and objects are unrelated.
- Considered and rejected: just raising the cut-off, because that would also drop good weak matches.