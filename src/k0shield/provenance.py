"""Six separate measures of a stream of reports or messages. Standard library only.

    N    volume: distinct events
    U    distinct documented origins, always shown with its bounds
    H_G  entropy between groups, from 0 to 1
    H_S  entropy of the known origins, in bits
    V    change of U and of the active groups, per unit of time
    C    calibrated confidence in the provenance links

None of them says whether a message is true or an email is dangerous.
Definitions, limits and proofs: docs/measures.md.
"""

import math
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass

UNKNOWN = "unknown"
STATES = ("observed", "derived", "estimated", "heuristic", "missing")
FIELDS = {"id", "time", "group", "parent", "origin", "score"}


@dataclass(frozen=True)
class Event:
    """One report or message.

    parent: id of the event it repeats; None if it is a documented origin
    (a person who received the email directly, a primary document);
    UNKNOWN if nobody knows where it comes from.
    origin: optional name shared by documented origins that are really the same source.
    score: optional raw score, from 0 to 1, of an estimated link to the parent.
    """
    id: str
    time: float
    group: str
    parent: str | None = UNKNOWN
    origin: str | None = None
    score: float | None = None

    def __post_init__(self):
        for name in ("id", "group"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name):
                raise ValueError(f"{name} must be a non-empty text")
        if self.id == UNKNOWN:
            raise ValueError(f"{UNKNOWN!r} is reserved and cannot be an id")
        if type(self.time) not in (int, float) or not math.isfinite(self.time):
            raise ValueError(f"event {self.id}: time must be a finite number")
        if self.parent is not None and (not isinstance(self.parent, str) or not self.parent):
            raise ValueError(f"event {self.id}: parent must be an id, null or 'unknown'")
        if self.origin is not None and self.parent is not None:
            raise ValueError(f"event {self.id}: only a documented origin can name its source")
        if self.score is not None and (
                self.parent in (None, UNKNOWN) or type(self.score) not in (int, float)
                or not 0 <= self.score <= 1):
            raise ValueError(f"event {self.id}: a score from 0 to 1 needs a parent")


@dataclass(frozen=True)
class Value:
    value: object
    state: str
    note: str = ""


def missing(note):
    return Value(None, "missing", note)


def parse(records):
    """Events from dictionaries. `parent` must be written, even when unknown."""
    events = []
    for r in records:
        if not isinstance(r, dict) or not {"id", "time", "group", "parent"} <= set(r):
            raise ValueError("every event needs id, time, group and parent")
        if extra := set(r) - FIELDS:
            raise ValueError(f"unknown fields: {', '.join(sorted(extra))}")
        events.append(Event(**r))
    return events


class Stream:
    """Deduplicated events with their chains resolved."""

    def __init__(self, events, groups):
        self.groups = tuple(groups)
        if len(self.groups) < 2 or len(set(self.groups)) != len(self.groups):
            raise ValueError("fix at least two distinct groups in advance")
        self.events = {}
        for e in events:
            if e.group not in self.groups:
                raise ValueError(f"event {e.id}: group {e.group!r} was not declared")
            if self.events.setdefault(e.id, e) != e:
                raise ValueError(f"event {e.id} appears twice with different content")
        self.top, self.estimated = {}, {}
        for e in self.events.values():
            self._resolve(e)

    def _resolve(self, event):
        """Follow the chain up. Top is ("origin", name) or ("open", id of the last known step)."""
        path, on_path, current = [], set(), event
        while True:
            if current.id in self.top:
                top = self.top[current.id]
                break
            if current.id in on_path:
                raise ValueError(f"event {current.id} is its own ancestor")
            path.append(current)
            on_path.add(current.id)
            if current.parent is None:
                # A shared source name and an event id are different things.
                top = ("origin", ("source", current.origin) if current.origin else ("event", current.id))
                break
            if current.parent == UNKNOWN:
                top = ("open", current.id)
                break
            if current.parent not in self.events:
                top = ("open", current.parent)      # the link points outside the data
                break
            parent = self.events[current.parent]
            if parent.time > current.time:
                raise ValueError(f"event {current.id} is older than the event it repeats")
            current = parent
        # A chain is estimated from its first scored link downwards.
        scored = self.estimated.get(current.id, False)
        for e in reversed(path):
            scored = scored or e.score is not None
            self.top[e.id], self.estimated[e.id] = top, scored

    def window(self, start, end):
        if not start < end:
            raise ValueError("a window needs start < end")
        return [e for e in self.events.values() if start <= e.time < end]

    def origins(self, events):
        known, still_open = Counter(), set()
        for e in events:
            kind, name = self.top[e.id]
            if kind == "origin":
                known[name] += 1
            else:
                still_open.add(name)
        return known, still_open

    def measure(self, start, end, previous=None, calibration=None):
        """The six measures on [start, end). previous: the (start, end) of the window before."""
        events = self.window(start, end)
        n = len(events)
        known, still_open = self.origins(events)
        traced = sum(known.values())
        links = [e for e in events if e.parent not in (None, UNKNOWN)]
        guessed = any(self.estimated[e.id] for e in events)
        # An unresolved chain hides one origin at most, and it may be one already counted.
        low, high = max(len(known), min(n, 1)), len(known) + len(still_open)
        out = {"N": Value(n, "observed")}
        if n == 0:
            nothing = missing("no events in the window")
            out |= {"U": Value(0, "derived"), "H_G": nothing, "H_S": nothing}
        else:
            state = "estimated" if guessed or still_open else "derived"
            out["U"] = Value(len(known), state,
                             f"{len(still_open)} chains with unknown origin" if still_open else "")
            per_group = Counter(e.group for e in events)
            out["H_G"] = Value(entropy(per_group.values()) / math.log2(len(self.groups)), "derived")
            out["H_S"] = (Value(entropy(known.values()), state) if known
                          else missing("no known origin"))
        out["U_low"], out["U_high"] = Value(low, "derived"), Value(high, "derived")
        out["traced"] = Value(traced / n, "derived") if n else missing("no events in the window")
        out["V"] = self._velocity(events, known, (start, end), previous)
        out["C"] = self._confidence(links, calibration)
        return out

    def _velocity(self, events, known, now, previous):
        if previous is None:
            return missing("first window")
        step = now[1] - previous[1]
        if step <= 0:
            raise ValueError("the previous window must end earlier")
        before = self.window(*previous)
        old, hidden = self.origins(before)
        sure = not (hidden or self.origins(events)[1]
                    or any(self.estimated[e.id] for e in before + events))
        groups = len({e.group for e in events}) - len({e.group for e in before})
        return Value(((len(known) - len(old)) / step, groups / step),
                     "derived" if sure else "estimated",
                     "origins and active groups per unit of time")

    @staticmethod
    def _confidence(links, calibration):
        if not links:
            return missing("no links in the window")
        if calibration is None:
            return missing("no independent calibration")
        if any(e.score is None for e in links):
            return missing("some links have no score")
        return Value(sum(calibration(e.score) for e in links) / len(links), "estimated")


def entropy(counts):
    """Shannon entropy in bits of positive counts."""
    counts = [c for c in counts if c]
    total = sum(counts)
    if not total:
        raise ValueError("entropy of nothing is undefined")
    return max(0.0, -sum(c / total * math.log2(c / total) for c in counts))


def calibrate(scores, correct, minimum=100):
    """Turn raw link scores into probabilities, from links checked by hand.

    Isotonic regression (pool adjacent violators): probabilities never fall as the
    score rises. Use links that played no part in building the scorer.
    """
    pairs = sorted(zip(scores, correct, strict=True))
    if len(pairs) < minimum:
        raise ValueError(f"calibration needs at least {minimum} checked links")
    blocks = []                          # [first score, sum, count]
    for score, ok in pairs:
        if blocks and blocks[-1][0] == score:
            blocks[-1][1] += bool(ok)
            blocks[-1][2] += 1
        else:
            blocks.append([score, int(bool(ok)), 1])
        while len(blocks) > 1 and (blocks[-2][1] * blocks[-1][2] >= blocks[-1][1] * blocks[-2][2]):
            _, s, c = blocks.pop()
            blocks[-1][1] += s
            blocks[-1][2] += c
    edges = [b[0] for b in blocks]
    values = [b[1] / b[2] for b in blocks]
    return lambda score: values[max(0, bisect_right(edges, score) - 1)]
