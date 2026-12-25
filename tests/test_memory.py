"""Extra tests for the Track 1 memory, beyond the supplied demos.

Run from the project folder:  python -m pytest tests -v
"""
import json
import sys
from pathlib import Path

import pytest

TRACK = Path(__file__).resolve().parent.parent / "round1" / "track1_memory"
sys.path.insert(0, str(TRACK / "starter"))
from memory import Memory, load_events, door_key  # noqa: E402

PRIOR = TRACK / "prior_experiences.json"
SITUATIONS = {q["id"]: q["situation"] for q in json.loads((TRACK / "test_situations.json").read_text())}


def ranked(results):
    """[(experience, score), ...] -> [("exp_022", 9), ...]"""
    return [(exp["id"], score) for exp, score in results]


@pytest.fixture
def empty_memory():
    return Memory(PRIOR)


@pytest.fixture
def run1_memory():
    mem = Memory(PRIOR)
    for ev in load_events(TRACK / "current_run_example.jsonl"):
        mem.add_event(ev)
    return mem


def move(step, start, direction, arrived, reason=None):
    """Build one MOVE event. reason=None means the move succeeded."""
    outcome = {"status": "success"} if reason is None else {"status": "failed", "reason": reason}
    return {"step": step, "location_id": start, "observed": [],
            "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": direction},
            "outcome": outcome, "arrived_at": arrived}


# Checks: glimpsed objects count as seen. Right answer: exp_022 first (9), exp_002 second (7).
def test_q2_kitchen_glimpse_ranking(empty_memory):
    results = ranked(empty_memory.retrieve(SITUATIONS["q2_kitchen_glimpse"]))
    assert results[0] == ("exp_022", 9)
    assert results[1] == ("exp_002", 7)


# Checks: the occlusion note is found for the study. Right answer: exp_008 first (11).
def test_q4_occlusion_ranking(empty_memory):
    results = ranked(empty_memory.retrieve(SITUATIONS["q4_occlusion"]))
    assert results[0] == ("exp_008", 11)


# Checks: a door that changes 3 times. Right answer: N of L1 is open now (step 6), 4 beliefs kept, 3 older contradicted.
def test_door_changes_three_times(empty_memory):
    diary = [
        move(1, "L0", "N", "L1"),                  # reach L1
        move(2, "L1", "N", "L1", "door_locked"),   # locked
        move(3, "L1", "N", "L4"),                  # open
        move(4, "L4", "S", "L1"),                  # walk back to L1
        move(5, "L1", "N", "L1", "door_locked"),   # locked
        move(6, "L1", "N", "L4"),                  # open
    ]
    for ev in diary:
        empty_memory.add_event(ev)

    door = [b for b in empty_memory.beliefs if door_key(b.fact) == "door N of L1"]
    assert [b.source for b in door] == ["step:2", "step:3", "step:5", "step:6"]
    assert [b.fact for b in door] == ["door N of L1 is locked", "door N of L1 is open",
                                      "door N of L1 is locked", "door N of L1 is open"]
    assert [b.status for b in door] == ["contradicted", "contradicted", "contradicted", "known"]
    assert empty_memory._current_door("L1", "N").source == "step:6"


# Checks: memory with no events doesn't crash. Right answer: start None, route [], no failures, no conflicts.
def test_empty_memory_does_not_crash(empty_memory):
    assert empty_memory.get_start_information() == {"start": None, "route": []}
    assert empty_memory.failed_actions() == []
    context = empty_memory.get_context({"location_id": "L0"})
    assert context["conflicts"] == []
    assert set(context) == {"prior", "current_run", "conflicts", "unknowns"}


# Checks: regression for the exp_010 miss (it ranked 4th). Right answer: 2 conflicts, exp_001 and exp_010, both vs step:4.
def test_exp010_regression_two_conflicts(run1_memory):
    context = run1_memory.get_context({"location_id": "L1", **SITUATIONS["q3_conflict"]})
    pairs = [(c["prior"]["id"], c["current_run"]["source"]) for c in context["conflicts"]]
    assert pairs == [("exp_001", "step:4"), ("exp_010", "step:4")]

#My own test yayyy: Tests for nothing relevant. A bathroom ahhh. Right answer: nothing returnss.
def test_bathroom_nothing_relevant(empty_memory):
    results = ranked(empty_memory.retrieve({"location_type": "bathroom", "visible": ["toothbrush"], "mission": "find cup"}))
    assert results == []