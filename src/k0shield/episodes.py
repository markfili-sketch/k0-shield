"""Invented episodes of email reports in eight departments. Used by EXP-2.

Every episode concerns one email subject and lasts 60 minutes.

    campaign    many people receive the email and report it; others only forward
    newsletter  same chains as a campaign, but the email is harmless
    echo        one to three people receive it; everybody else forwards a warning
    quiet       fewer than ten reports

Campaign and echo draw size, times and departments from the *same* distribution, so
volume and groups cannot tell them apart. Only the chains differ.
"""

import random

from .provenance import UNKNOWN, Event

GROUPS = tuple("ABCDEFGH")
MINUTES = 60


def episode(seed, kind):
    rng = random.Random(f"{kind}/{seed}")
    n = rng.randint(0, 9) if kind == "quiet" else rng.randint(20, 120)
    scale = rng.uniform(5, 30)
    times = []
    while len(times) < n:
        t = rng.expovariate(1 / scale)
        if t < MINUTES:
            times.append(t)
    times.sort()
    active = rng.sample(GROUPS, rng.randint(2, 8))
    if kind in ("campaign", "newsletter"):
        share = rng.uniform(0.2, 0.8)
        direct = {0} | {i for i in range(n) if rng.random() < share}
    elif kind == "echo":
        direct = {0} | {rng.randrange(min(n, 10)) for _ in range(rng.randint(0, 2))}
    elif kind == "quiet":
        direct = set(range(n))
    else:
        raise ValueError(f"unknown kind: {kind}")
    return [Event(f"{seed}-{i}", times[i], rng.choice(active),
                  None if i in direct else f"{seed}-{rng.randrange(i)}") for i in range(n)]


def damage(events, seed, lost=0.0, false_origin=0.0):
    """Provenance as an analyst would see it.

    lost: chance that the source of an event, whatever it is, is unknown.
    false_origin: chance that a copy looks like a direct receipt.
    """
    rng, out = random.Random(f"damage/{seed}"), []
    for e in events:
        a, b = rng.random(), rng.random()       # always two draws: levels stay paired
        parent = e.parent
        if parent is not None and b < false_origin:
            parent = None
        if a < lost:
            parent = UNKNOWN
        out.append(Event(e.id, e.time, e.group, parent))
    return out
