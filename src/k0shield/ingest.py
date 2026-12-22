"""Stage 1: raw messages in, a file of events out. Standard library only, no network.

Without a filter the events come from the metadata alone. With a filter (docs/contracts.md)
only messages that repeat or support the claim become events. Denials, quotations and
questions go to `reactions`: counted, but neither confirmations nor copies. The text of a
message is read by the filter and never copied to the output.
"""

from dataclasses import dataclass
from typing import Protocol

from .provenance import UNKNOWN, Stream, parse

FUNCTIONS = ("endorsement", "denial", "quotation", "question", "ambiguity")
STANCES = ("supports", "rejects", "neutral", "unclear")
FIELDS = {"id", "time", "group", "parent", "origin", "text"}


@dataclass(frozen=True)
class Label:
    """What a filter says about one text: the act, the position on the claim, a raw score."""
    function: str
    stance: str
    score: float

    def __post_init__(self):
        if self.function not in FUNCTIONS or self.stance not in STANCES:
            raise ValueError(f"unknown label: {self.function}, {self.stance}")
        if type(self.score) not in (int, float) or not 0 <= self.score <= 1:
            raise ValueError("the score of a label goes from 0 to 1")


class Filter(Protocol):
    name: str

    def label(self, text: str, claim: str) -> Label: ...

    def link(self, message: dict, earlier: list[dict]) -> tuple[str, float] | None:
        """A guessed parent for a message of unknown origin, with its score. None if unsure."""


def confirms(label):
    """Endorsement that supports the claim. Anything uncertain is not a confirmation."""
    return label.function == "endorsement" and label.stance == "supports"


def reacts(label):
    return label.function in ("denial", "quotation", "question") or label.stance == "rejects"


def ingest(data, language_filter=None):
    """From a messages file (schemas/messages-v1.json) to an events file (events-v1.json)."""
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError('unknown file version: expected "version": 1')
    if not {"domain", "claim", "groups", "windows", "messages"} <= set(data):
        raise ValueError("the file needs domain, claim, groups, windows and messages")
    events, reactions, earlier = [], [], []
    for m in data["messages"]:
        if not isinstance(m, dict) or not {"id", "time", "group", "text"} <= set(m):
            raise ValueError("every message needs id, time, group and text")
        if extra := set(m) - FIELDS:
            raise ValueError(f"unknown fields: {', '.join(sorted(extra))}")
    for m in sorted(data["messages"], key=lambda m: m["time"]):
        # What nobody recorded is unknown. It is never an origin.
        event = {"id": m["id"], "time": m["time"], "group": m["group"],
                 "parent": m.get("parent", UNKNOWN)}
        if m.get("origin") is not None:
            event["origin"] = m["origin"]
        if language_filter:
            label = language_filter.label(m["text"], data["claim"])
            if reacts(label):
                reactions.append({"id": m["id"], "time": m["time"], "group": m["group"],
                                  "function": label.function, "stance": label.stance,
                                  "score": label.score})
                continue
            if not confirms(label) and event["parent"] is None:
                event["parent"] = UNKNOWN        # a doubtful text cannot be an origin
                event.pop("origin", None)
            elif event["parent"] == UNKNOWN:
                guess = language_filter.link(m, earlier)
                if guess:
                    event["parent"], event["score"] = guess
            earlier.append(m)
        events.append(event)
    out = {"version": 1, "domain": data["domain"], "groups": data["groups"],
           "windows": data["windows"], "events": events}
    if language_filter:
        out |= {"filter": language_filter.name, "reactions": reactions}
    Stream(parse(events), data["groups"])        # refuse a broken result here, not later
    return out
