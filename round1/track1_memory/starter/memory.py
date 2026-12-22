"""Track 1 starter. Loading, storage and the interface are done. The thinking is yours.

Replace every `raise NotImplementedError`. You may change anything, as long as the three
Round 2 functions (add_event, get_context, get_start_information) keep their inputs and outputs.
"""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

# ---------------------------------------------------------- retrieve() settings
ROOM_POINTS = 3          # same location_type
OBJECT_POINTS = 2        # each visible object both situations share
MISSION_WORD_POINTS = 1  # each mission word both share (small words ignored)
# Drop matches scoring below this. Set to None to switch the threshold off.
RETRIEVE_THRESHOLD = 5
# Also drop a match whose only points come from the mission (room or object must match).
REQUIRE_NON_MISSION_MATCH = True
SMALL_WORDS = {"a", "an", "the", "to", "of", "in", "on", "at", "and", "or", "for", "from", "with"}


def mission_words(mission):
    words = (mission or "").lower().replace(",", " ").split()
    return {w for w in words if w not in SMALL_WORDS}


def seen_objects(situation):
    """Visible objects plus anything glimpsed through a doorway."""
    objects = set(situation.get("visible", []))
    for glimpsed in situation.get("glimpses", {}).values():
        objects.update(glimpsed)
    return objects


@dataclass
class Belief:
    """One remembered fact, with where it came from (provenance)."""
    fact: str                      # e.g. "door N of L1 is locked"
    location: str | None           # e.g. "L1"
    source: str                    # step number ("step:9") or experience id ("exp_001")
    observed_at: int | str         # step number, or a date for prior experiences
    confidence: float              # 0 to 1
    status: str = "known"          # known | unknown | inferred | contradicted
    kind: str = "observed"         # observed | inferred
    persistence: str = "temporary" # persistent (e.g. "kitchens have fridges") | temporary (e.g. "door locked now")
    supporting: list = field(default_factory=list)   # sources that agree
    counterexamples: list = field(default_factory=list)


class Memory:
    def __init__(self, prior_path):
        self.prior = json.loads(Path(prior_path).read_text())
        self.events = []      # current-run events, in order
        self.beliefs = []     # Belief objects, built from events and consolidation

    # ------------------------------------------------------------ prior layer
    def retrieve(self, situation, k=3):
        """Return up to k relevant prior experiences as [(experience, score), ...].
        Return [] when nothing is relevant (test q5_unknown)."""
        room = situation.get("location_type")
        objects = seen_objects(situation)
        words = mission_words(situation.get("mission"))

        results = []
        for exp in self.prior:
            past = exp["situation"]
            room_score = ROOM_POINTS if room and past.get("location_type") == room else 0
            object_score = OBJECT_POINTS * len(objects & seen_objects(past))
            mission_score = MISSION_WORD_POINTS * len(words & mission_words(past.get("mission")))
            score = room_score + object_score + mission_score

            if RETRIEVE_THRESHOLD is not None:
                if score < RETRIEVE_THRESHOLD:
                    continue
                if REQUIRE_NON_MISSION_MATCH and room_score + object_score == 0:
                    continue
            if score > 0:
                results.append((exp, score))

        results.sort(key=lambda pair: pair[1], reverse=True)  # stable: ties keep file order
        return results[:k]

    # ------------------------------------------------------- current-run layer
    def add_event(self, event):
        self.events.append(event)
        self._update_beliefs(event)

    def _update_beliefs(self, event):
        """TODO: turn an event into Beliefs with provenance. Mark older beliefs it contradicts.
        Left empty so the starter runs. Fill it in."""
        pass

    def visited(self):
        raise NotImplementedError

    def last_seen_at(self, location_id):
        raise NotImplementedError

    def failed_actions(self):
        raise NotImplementedError

    def get_start_information(self):
        """-> {"start": "L0", "route": ["L0", "L1", ...]}"""
        raise NotImplementedError

    # ------------------------------------------------------------- both layers
    def get_context(self, current_observation):
        """-> {"prior": [...], "current_run": [...], "conflicts": [...], "unknowns": [...]}
        unknowns: what memory has no evidence about (a curiosity signal)."""
        raise NotImplementedError

    def consolidate(self, min_support=3):
        """Turn repeated observations into a cautious lesson (a persistent Belief).
        Keep the supporting sources. A counterexample lowers confidence, it doesn't delete."""
        raise NotImplementedError

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
