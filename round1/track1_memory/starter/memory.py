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
# Count objects glimpsed through doorways as seen when scoring retrieve(). Set False to ignore glimpses.
COUNT_GLIMPSES = True
# get_context() checks this many retrieved experiences for conflicts ("prior" still shows the top 3).
CONFLICT_CHECK_K = 10
SMALL_WORDS = {"a", "an", "the", "to", "of", "in", "on", "at", "and", "or", "for", "from", "with"}


def mission_words(mission):
    words = (mission or "").lower().replace(",", " ").split()
    return {w for w in words if w not in SMALL_WORDS}


# ------------------------------------------------------ belief confidence settings
SEEN_CONFIDENCE = 0.9         # object seen clearly in the room
SEEN_PARTLY_CONFIDENCE = 0.5  # object partly hidden
GLIMPSE_CONFIDENCE = 0.6      # object glimpsed through a doorway
DOOR_CONFIDENCE = 1.0         # walking through (or bumping into) a door is direct proof


OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}
KITCHEN_CUES = {"fridge", "stove", "sink"}   # consolidate(): objects that suggest a kitchen


def describe(obj):
    """{"label": "plant", "attributes": {"color": "green"}} -> "green plant"."""
    color = obj.get("attributes", {}).get("color")
    return f"{color} {obj['label']}" if color else obj["label"]


def door_key(fact):
    """"door N of L1 is locked" -> "door N of L1". None if the fact isn't about a door."""
    if not fact.startswith("door ") or " is " not in fact:
        return None
    return fact.rsplit(" is ", 1)[0]


def seen_objects(situation):
    """Visible objects plus anything glimpsed through a doorway (if COUNT_GLIMPSES is on)."""
    objects = set(situation.get("visible", []))
    if COUNT_GLIMPSES:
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

            if RETRIEVE_THRESHOLD is not None and score < RETRIEVE_THRESHOLD:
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
        """Turn one event into Beliefs, each tagged with the step it came from.
        location_id = room where the step started, arrived_at = room where it ended."""
        step = event["step"]
        source = f"step:{step}"
        room = event["location_id"]
        outcome = event.get("outcome", {})

        # 1. Objects seen in the room the step started in.
        for obj in event.get("observed", []):
            hidden = obj.get("partially_visible", False)
            self.beliefs.append(Belief(
                fact=f"{describe(obj)} seen in {room}", location=room, source=source,
                observed_at=step, confidence=SEEN_PARTLY_CONFIDENCE if hidden else SEEN_CONFIDENCE))

        # 2. Objects glimpsed through a doorway (EXPLORE). Seen from afar, so less sure.
        for direction, labels in outcome.get("glimpses", {}).items():
            for label in labels:
                self.beliefs.append(Belief(
                    fact=f"{label} glimpsed through door {direction} of {room}", location=room,
                    source=source, observed_at=step, confidence=GLIMPSE_CONFIDENCE))

        # 3. A move tells us about one door: room + direction.
        action = event.get("action", {})
        if action.get("action") == "MOVE_TO_ADJACENT_LOCATION":
            if outcome.get("status") == "success":
                state = "open"
            elif outcome.get("reason") == "door_locked":
                state = "locked"
            else:
                state = outcome.get("reason") or "failed"   # e.g. no_doorway
            self._add_door_belief(room, action["direction"], state, step)

    def _add_door_belief(self, room, direction, state, step):
        key = f"door {direction} of {room}"
        new = Belief(fact=f"{key} is {state}", location=room, source=f"step:{step}",
                     observed_at=step, confidence=DOOR_CONFIDENCE)
        for old in self.beliefs:
            if old.status == "contradicted" or door_key(old.fact) != key:
                continue
            if old.fact == new.fact:          # agrees: they back each other up
                old.supporting.append(new.source)
                new.supporting.append(old.source)
            else:                             # disagrees: newer wins, older is kept
                old.status = "contradicted"
                old.counterexamples.append(new.source)
                new.counterexamples.append(old.source)
        self.beliefs.append(new)

    def visited(self):
        """Rooms the robot has been in, in first-visit order."""
        rooms = []
        for ev in self.events:
            for room in (ev["location_id"], ev.get("arrived_at")):
                if room and room not in rooms:
                    rooms.append(room)
        return rooms

    def last_seen_at(self, location_id):
        """Latest step the robot was in this room, plus what it last saw there."""
        last_step = None
        last_seen = None
        for ev in self.events:
            if location_id in (ev["location_id"], ev.get("arrived_at")):
                last_step = ev["step"]
            if ev["location_id"] == location_id:      # 'observed' is the starting room's view
                last_seen = {"step": ev["step"],
                             "observed": [describe(o) for o in ev.get("observed", [])]}
        if last_step is None:
            return None
        return {"room": location_id, "step": last_step, "last_observation": last_seen}

    def failed_actions(self):
        """Every failed move: step, room, action and reason."""
        return [{"step": ev["step"], "room": ev["location_id"], "action": ev["action"],
                 "reason": ev["outcome"].get("reason")}
                for ev in self.events
                if ev["action"].get("action") == "MOVE_TO_ADJACENT_LOCATION"
                and ev["outcome"].get("status") != "success"]

    def get_start_information(self):
        """-> {"start": "L0", "route": ["L0", "L1", ...]}
        Only successful moves add to the route. Failed moves and EXPLORE never do."""
        if not self.events:
            return {"start": None, "route": []}
        start = self.events[0]["location_id"]
        route = [start]
        for ev in self.events:
            if (ev["action"].get("action") == "MOVE_TO_ADJACENT_LOCATION"
                    and ev["outcome"].get("status") == "success"):
                route.append(ev["arrived_at"])
        return {"start": start, "route": route}

    # ------------------------------------------------------------- both layers
    def get_context(self, current_observation):
        """-> {"prior": [...], "current_run": [...], "conflicts": [...], "unknowns": [...]}
        unknowns: what memory has no evidence about (a curiosity signal)."""
        room = current_observation.get("location_id")

        # prior: old experiences like this situation. Missing keys just give a weak or empty list.
        situation = {key: current_observation[key]
                     for key in ("location_type", "visible", "mission", "glimpses")
                     if key in current_observation}
        prior = self.retrieve(situation)
        # Conflicts look deeper than the top 3, so a disagreeing note ranked 4th isn't missed.
        # The threshold still applies inside retrieve().
        conflict_pool = self.retrieve(situation, k=CONFLICT_CHECK_K)

        # current_run: everything believed about this room (doors with history, objects seen, glimpses).
        here = sorted((b for b in self.beliefs if b.location == room), key=lambda b: b.observed_at)
        current_run = [asdict(b) for b in here]

        return {"prior": [{"experience": exp, "score": score} for exp, score in prior],
                "current_run": current_run,
                "conflicts": self._conflicts(room, conflict_pool),
                "unknowns": self._unknowns(room, current_observation)}

    def _current_door(self, room, direction):
        """The newest belief about one door, or None if it was never tried."""
        key = f"door {direction} of {room}"
        doors = [b for b in self.beliefs if door_key(b.fact) == key]
        return doors[-1] if doors else None

    def _conflicts(self, room, prior):
        """Old advice vs this run, both ways:
        prior moved D and it worked  <->  this run found door D locked/failed
        prior moved D and it failed  <->  this run found door D open
        A prior note that agrees with this run is support, not a conflict."""
        conflicts = []
        for exp, _score in prior:
            action = exp["action"]
            if action.get("action") != "MOVE_TO_ADJACENT_LOCATION":
                continue
            door = self._current_door(room, action["direction"])
            if door is None:
                continue
            prior_worked = exp["outcome"] == "success"
            door_open = door.fact.endswith(" is open")
            if prior_worked == door_open:
                continue                                  # they agree
            conflicts.append({
                "door": door_key(door.fact),
                "prior": {"id": exp["id"], "environment": exp["environment"],
                          "says": f"MOVE {action['direction']} -> {exp['outcome']}: {exp['lesson']}",
                          "last_seen": exp["last_seen"]},
                "current_run": {"source": door.source, "says": door.fact, "status": door.status},
                "newer": "current_run",
                "why_newer": (f"{door.source} is from this run, which happens after the prior "
                              f"note was last seen ({exp['last_seen']}) in {exp['environment']}"),
            })
        return conflicts

    def _unknowns(self, room, observation):
        """Exits of this room the robot never tried. Never treated as blocked.
        Seen exits come from EXPLORE glimpses (and the observation's 'exits', if given).
        The exit opposite the way the robot came in probably leads back: 'inferred'."""
        tried = {ev["action"]["direction"] for ev in self.events
                 if ev["location_id"] == room
                 and ev["action"].get("action") == "MOVE_TO_ADJACENT_LOCATION"}

        seen = {}   # direction -> {"glimpsed": [...], "source": "step:N"}
        for ev in self.events:
            if ev["location_id"] == room:
                for direction, labels in ev.get("outcome", {}).get("glimpses", {}).items():
                    seen[direction] = {"glimpsed": labels, "source": f"step:{ev['step']}"}
        for ex in observation.get("exits", []):
            direction = ex["direction"] if isinstance(ex, dict) else ex
            seen.setdefault(direction, {"glimpsed": [], "source": "current observation"})

        came_from = {}   # direction -> (previous room, step)
        for ev in self.events:
            if (ev.get("arrived_at") == room and ev["location_id"] != room
                    and ev["outcome"].get("status") == "success"):
                came_from[OPPOSITE[ev["action"]["direction"]]] = (ev["location_id"], ev["step"])

        unknowns = []
        for direction in sorted(set(seen) | set(came_from)):
            if direction in tried:
                continue
            entry = {"exit": f"door {direction} of {room}", "status": "unknown",
                     "note": "never tried from this room, so not known to be open or blocked"}
            if direction in seen:
                entry["glimpsed"] = seen[direction]["glimpsed"]
                entry["source"] = seen[direction]["source"]
            if direction in came_from:
                prev, step = came_from[direction]
                entry["status"] = "inferred"
                entry["leads_to"] = prev
                entry["note"] = (f"probably leads back to {prev}: the robot entered {room} from "
                                 f"{prev} at step {step}, but never tried this exit from {room}")
            unknowns.append(entry)
        return unknowns

    def consolidate(self, min_support=3):
        """Turn repeated observations into a cautious lesson (a persistent Belief).
        Keep the supporting sources. A counterexample lowers confidence, it doesn't delete.
        Each rule names only the cue; supporting and contradicting notes are found by scanning
        the prior data. Evidence is counted in times_observed, for and against.
        confidence = (support + 1) / (support + against + 2): starts at 50/50, never reaches 1."""
        new = []
        for fact, support, against in (self._kitchen_cue_evidence(), self._cup_saucer_evidence()):
            s = sum(e["times_observed"] for e in support)
            c = sum(e["times_observed"] for e in against)
            if s < min_support:
                continue
            new.append(Belief(
                fact=f"{fact} (support {s}, against {c}; confidence ({s}+1)/({s}+{c}+2))",
                location=None, source="consolidation",
                observed_at=max(e["last_seen"] for e in support),
                confidence=round((s + 1) / (s + c + 2), 2),
                status="inferred", kind="inferred", persistence="persistent",
                supporting=[e["id"] for e in support],
                counterexamples=[e["id"] for e in against]))

        # Re-running replaces the old lessons instead of adding duplicates.
        rules = {b.fact.split(" (support")[0] for b in new}
        self.beliefs = [b for b in self.beliefs
                        if not (b.source == "consolidation" and b.fact.split(" (support")[0] in rules)]
        self.beliefs.extend(new)
        return new

    def _kitchen_cue_evidence(self):
        """Notes that SAW a fridge, stove or sink. Support: the note confirms a kitchen
        (room type or tag). Against: a cue was seen but the note doesn't confirm a kitchen."""
        support, against = [], []
        for exp in self.prior:
            if not set(exp["situation"].get("visible", [])) & KITCHEN_CUES:
                continue
            confirmed = (exp["situation"].get("location_type") == "kitchen" or "kitchen" in exp["tags"])
            (support if confirmed else against).append(exp)
        return ("Seeing a fridge, stove or sink means that room is a kitchen", support, against)

    def _cup_saucer_evidence(self):
        """Notes where 'cup' AND 'saucer' are both in visible ('mug' is not a cup, like retrieve()).
        Support: the room was a dining room. Against: any other room."""
        support, against = [], []
        for exp in self.prior:
            seen = set(exp["situation"].get("visible", []))
            if not {"cup", "saucer"} <= seen:
                continue
            in_dining = exp["situation"].get("location_type") == "dining_room"
            (support if in_dining else against).append(exp)
        return ("A cup next to a saucer is usually in the dining room", support, against)

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
