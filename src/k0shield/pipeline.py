"""Stages 2 to 4: events in, report out. Standard library only, no network.

Contracts: docs/contracts.md. Nothing here imports the network model or K-theory.
"""

from collections import Counter
from dataclasses import replace

from .ingest import FUNCTIONS, STANCES
from .provenance import Stream, Value, missing, parse

LEVELS = ("observed", "derived")


def check(data):
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError('unknown file version: expected "version": 1')
    if not {"domain", "groups", "windows", "events"} <= set(data):
        raise ValueError("the file needs domain, groups, windows and events")
    if data["domain"] not in ("cyber", "information"):
        raise ValueError("domain must be 'cyber' or 'information'")
    if "reactions" in data and not data.get("filter"):
        raise ValueError("reactions need the name of the filter that found them")
    known = {"version", "domain", "note", "groups", "windows", "events", "filter", "reactions"}
    if extra := set(data) - known:
        raise ValueError(f"unknown fields: {', '.join(sorted(extra))}")
    return data


def priority_action(stream, events):
    """Which declared origins a person contacts first (LEM-8): the two most repeated ones."""
    known, _ = stream.origins(events)
    first = {}
    for e in sorted(stream.events.values(), key=lambda e: (e.time, e.id)):
        kind, name = stream.top[e.id]
        if kind == "origin" and e.parent is None:
            first.setdefault(name, e.id)
    contact = [first[name] for name, _ in sorted(
        known.items(), key=lambda item: (-item[1], first[item[0]]))[:2]]
    way = "through a channel that does not come from the messages, such as a known phone number"
    if len(contact) == 2:
        text = f"Contact the declared origins {contact[0]} and {contact[1]} {way}."
    elif contact:
        text = (f"Contact the only declared origin, {contact[0]}, {way}. "
                "There is no second origin, so nothing is confirmed yet.")
    else:
        text = "No origin is documented. Find out who saw the source directly before anything else."
    return {"text": text, "contact": contact}


def report(data):
    """The report-v1 document: six measures, reactions and priority action of every window."""
    check(data)
    stream = Stream(parse(data["events"]), data["groups"])
    filtered = data.get("filter")
    reactions = data.get("reactions", [])
    seen = set(stream.events)
    for r in reactions:
        if r["function"] not in FUNCTIONS or r["stance"] not in STANCES:
            raise ValueError(f"reaction {r['id']}: unknown label")
        if r["group"] not in stream.groups or r["id"] in seen:
            raise ValueError(f"reaction {r['id']}: undeclared group or repeated id")
        seen.add(r["id"])
    out, previous = [], None
    for start, end in data["windows"]:
        found = stream.measure(start, end, previous=previous)
        if filtered:
            # The filter chose which messages count: nothing after it is a plain observation.
            found = {k: replace(v, state="estimated") if v.state in LEVELS else v
                     for k, v in found.items()}
            count = Counter(r["function"] for r in reactions if start <= r["time"] < end)
            found["reactions"] = Value(dict(sorted(count.items())), "estimated",
                                       "talk about the claim without confirming it")
        else:
            found["reactions"] = missing("no language filter")
        out.append({"window": [start, end], "measures": found,
                    "priority_action": priority_action(stream, stream.window(start, end))})
        previous = (start, end)
    return {"version": 1, "domain": data["domain"], "filter": filtered, "windows": out}


def plain(document):
    """The same report made of JSON types only."""
    return document | {"windows": [w | {"measures": {
        k: {"value": list(v.value) if isinstance(v.value, tuple) else v.value,
            "state": v.state, "note": v.note} for k, v in w["measures"].items()}}
        for w in document["windows"]]}
