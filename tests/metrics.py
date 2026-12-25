"""Retrieval metrics for the Track 1 memory, plus ablations.

Run from the project folder:  python tests/metrics.py

How it counts:
  right first   - the answer-sheet note is ranked 1st by retrieve()
  in top 3      - the answer-sheet note is anywhere in retrieve()'s top 3 (k=3)
  nothing right - a "should return nothing" case gives an empty list
Supplied cases come from test_situations.json (q1-q5). My own cases are written below.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACK = ROOT / "round1" / "track1_memory"
sys.path.insert(0, str(TRACK / "starter"))
import memory  # noqa: E402

SITUATIONS = {q["id"]: q["situation"] for q in json.loads((TRACK / "test_situations.json").read_text())}

# Answer sheet. "find": situation -> note that should be ranked first. "empty": nothing is relevant.
CASES = {
    "supplied": {
        "find": {
            "q1_retrieve": (SITUATIONS["q1_retrieve"], "exp_003"),
            "q2_kitchen_glimpse": (SITUATIONS["q2_kitchen_glimpse"], "exp_022"),
            "q3_conflict": (SITUATIONS["q3_conflict"], "exp_001"),
            "q4_occlusion": (SITUATIONS["q4_occlusion"], "exp_008"),
        },
        "empty": {
            "q5_unknown": SITUATIONS["q5_unknown"],
        },
    },
    "own": {
        "find": {},
        "empty": {
            "bathroom_toothbrush": {"location_type": "bathroom", "visible": ["toothbrush"],
                                    "mission": "find cup"},
        },
    },
}

# (label, RETRIEVE_THRESHOLD, REQUIRE_NON_MISSION_MATCH, COUNT_GLIMPSES)
SETTINGS = [
    ("normal", 5, True, True),
    ("threshold off", None, True, True),
    ("mission-only rule off", 5, False, True),
    ("threshold AND mission-only rule off", None, False, True),
    ("glimpses off", 5, True, False),
]


def score_group(mem, group, details):
    first = top3 = empty = 0
    for qid, (situation, answer) in group["find"].items():
        ids = [exp["id"] for exp, _ in mem.retrieve(situation, k=3)]
        first += bool(ids) and ids[0] == answer
        top3 += answer in ids
        details.append(f"{qid} (want {answer} first): {ids}")
    for qid, situation in group["empty"].items():
        ids = [exp["id"] for exp, _ in mem.retrieve(situation, k=3)]
        empty += ids == []
        details.append(f"{qid} (want []): {ids}")
    return first, top3, empty


def fraction(got, total):
    return f"{got}/{total}" if total else "-"


def pytest_summary():
    """Run the pytest suite with the default settings and return e.g. '6/6 passed'."""
    out = subprocess.run([sys.executable, "-m", "pytest", str(ROOT / "tests"), "-q", "-p", "no:cacheprovider"],
                         capture_output=True, text=True, cwd=ROOT).stdout
    passed = sum(int(n) for n in re.findall(r"(\d+) passed", out))
    failed = sum(int(n) for n in re.findall(r"(\d+) (?:failed|error)", out))
    return f"{passed}/{passed + failed} passed"


def main():
    names = ("RETRIEVE_THRESHOLD", "REQUIRE_NON_MISSION_MATCH", "COUNT_GLIMPSES")
    original = {n: getattr(memory, n) for n in names}

    rows = []
    for label, threshold, rule, glimpses in SETTINGS:
        memory.RETRIEVE_THRESHOLD, memory.REQUIRE_NON_MISSION_MATCH, memory.COUNT_GLIMPSES = threshold, rule, glimpses
        mem = memory.Memory(TRACK / "prior_experiences.json")
        details = []
        rows.append((label, score_group(mem, CASES["supplied"], details), score_group(mem, CASES["own"], details)))
        print(f"--- {label}")
        for line in details:
            print("   ", line)

    for n, value in original.items():
        setattr(memory, n, value)

    sup, own = CASES["supplied"], CASES["own"]
    print()
    print("| setting | supplied: right first | supplied: in top 3 | supplied: nothing right "
          "| own: right first | own: in top 3 | own: nothing right |")
    print("|---|---|---|---|---|---|---|")
    for label, (s1, s3, se), (o1, o3, oe) in rows:
        print(f"| {label} | {fraction(s1, len(sup['find']))} | {fraction(s3, len(sup['find']))} "
              f"| {fraction(se, len(sup['empty']))} | {fraction(o1, len(own['find']))} "
              f"| {fraction(o3, len(own['find']))} | {fraction(oe, len(own['empty']))} |")
    print()
    print(f"pytest (tests/, default settings): {pytest_summary()}")


if __name__ == "__main__":
    main()
