"""Second implementation of EXP-2 and EXP-4: episodes, damage, measures, alarms.

Imports nothing from k0shield. Only the draws repeat the declared recipe, call by call, so that
the results must agree exactly. Chains are resolved forwards, once per event, and the values
grow minute by minute instead of being computed again on every window.
"""

import random
from math import log2

import numpy as np

DEPARTMENTS = tuple("ABCDEFGH")
LEVELS = ([(x, 0.0) for x in (0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95)]
          + [(0.0, x) for x in (0.05, 0.1, 0.2, 0.4)])
COLUMNS = ("N", "H_G", "U", "U_high", "H_S", "all")


def bits(counts):
    total = sum(counts)
    return log2(total) - sum(c * log2(c) for c in counts if c) / total if total else 0.0


def moments(draw, n, scale):
    kept = []
    while len(kept) < n:
        t = draw.expovariate(1 / scale)
        if t < 60:
            kept.append(t)
    return sorted(kept)


def records(seed, kind, lost, false):
    """Lists of time, department and source. Source: -1 origin, -2 unknown, else a position."""
    draw = random.Random(f"{kind}/{seed}")
    n = draw.randint(0, 9) if kind == "quiet" else draw.randint(20, 120)
    times = moments(draw, n, draw.uniform(5, 30))
    places = draw.sample(DEPARTMENTS, draw.randint(2, 8))
    original = [True] * n
    if kind == "echo":
        extra = {draw.randrange(min(n, 10)) for _ in range(draw.randint(0, 2))}
        original = [i == 0 or i in extra for i in range(n)]
    elif kind != "quiet":
        share = draw.uniform(0.2, 0.8)
        lucky = [draw.random() < share for _ in range(n)]
        original = [i == 0 or lucky[i] for i in range(n)]
    where, source = [], []
    for i in range(n):
        where.append(draw.choice(places))
        source.append(-1 if original[i] else draw.randrange(i))
    noise = random.Random(f"damage/{seed}")
    for i in range(n):
        gone, faked = noise.random() < lost, noise.random() < false
        if gone:
            source[i] = -2
        elif faked:
            source[i] = -1
    return times, where, source


def minutes(task):
    """60 rows: N, H_G, U, U_high, H_S, new origins, new departments, all since the start."""
    times, where, source = records(*task)
    root, groups, known, unknown = [], {}, {}, set()
    rows, i = [], 0
    for minute in range(1, 61):
        origins, active = len(known), len(groups)
        while i < len(times) and times[i] < minute:
            root.append(i if source[i] < 0 else root[source[i]])
            groups[where[i]] = groups.get(where[i], 0) + 1
            if source[root[i]] == -1:
                known[root[i]] = known.get(root[i], 0) + 1
            else:
                unknown.add(root[i])
            i += 1
        change = (len(known) - origins, len(groups) - active) if minute > 1 else (0, 0)
        rows.append([i, bits(groups.values()) / 3, len(known), len(known) + len(unknown),
                     bits(known.values()), *change])
    return rows


def logistic(x, y):
    """Ridge logistic regression on standardised columns, solved by Newton's method."""
    centre, spread = x.mean(axis=0), x.std(axis=0)
    z = np.column_stack([(x - centre) / spread, np.ones(len(x))])
    penalty, w = np.diag([1.0] * x.shape[1] + [0.0]), np.zeros(x.shape[1] + 1)
    for _ in range(50):
        p = 1 / (1 + np.exp(-z @ w))
        step = np.linalg.solve((z.T * (p * (1 - p))) @ z + penalty, z.T @ (p - y) + penalty @ w)
        w -= step
        if abs(step).max() < 1e-10:
            break
    return lambda v: (v - centre) / spread @ w[:-1] + w[-1]


def detection(pool, seed, size):
    """Rows of detection.csv without the intervals."""
    def values(stage, kind, lost=0.0, false=0.0):
        first = seed + 100000 * stage
        return np.array(pool.map(minutes, [(s, kind, lost, false)
                                           for s in range(first, first + size)], chunksize=50))
    used = [0, 1, 2, 4, 5, 6]
    learn = [values(0, k)[:, 4::5][:, :, used].reshape(-1, 6)
             for k in ("campaign", "echo", "quiet")]
    model = logistic(np.concatenate(learn),
                     np.repeat([1.0, 0.0, 0.0], [len(v) for v in learn]))

    def running(v):
        return np.maximum.accumulate(np.dstack([v[:, :, :5], model(v[:, :, used])]), axis=1)
    out, clean = [], None
    for lost, false in LEVELS:
        calm = np.concatenate([running(values(1, k, lost, false))[:, -1]
                               for k in ("echo", "quiet")])
        same = np.array([smallest(column) for column in calm.T])
        clean = same if clean is None else clean
        found = {k: running(values(2, k, lost, false))
                 for k in ("campaign", "newsletter", "echo", "quiet")}
        for name, limit in (("same quality", same), ("clean data", clean)):
            when = {k: np.where(v[:, -1] > limit, 61 - (v > limit).sum(axis=1), 0)
                    for k, v in found.items()}      # the running maximum stays above the limit
            for j, column in enumerate(COLUMNS):
                rate = {k: float((v[:, j] > 0).mean()) for k, v in when.items()}
                mine, volume = when["campaign"][:, j], when["campaign"][:, 0]
                both = (mine > 0) & (volume > 0)
                out.append({"lost": lost, "false_origin": false, "limits_from": name,
                            "score": column, "limit": float(limit[j]), "detected": rate["campaign"],
                            "gain_over_N": rate["campaign"] - float((volume > 0).mean()),
                            "false_alarms": (rate["echo"] + rate["quiet"]) / 2,
                            "echo": rate["echo"], "quiet": rate["quiet"],
                            "newsletter": rate["newsletter"], "both_detected": int(both.sum()),
                            "minutes_earlier_than_N":
                                float((volume - mine)[both].mean()) if both.any() else ""})
    return out


def smallest(column, one_in=20):
    """Smallest observed value that at most one episode in `one_in` exceeds."""
    for v in np.unique(column):
        if one_in * int((column > v).sum()) <= len(column):
            return v


def claimed(seed, extra, forger):
    """EXP-4: time, department and source of every record, with real or invented origins."""
    draw = random.Random(f"exp4/{seed}/{extra}/{forger}")
    n, scale = draw.randint(20, 120), draw.uniform(5, 30)
    times = moments(draw, n, scale)
    places = draw.sample(DEPARTMENTS, draw.randint(2, 8))
    where = [draw.choice(places) for _ in range(n)]
    if forger == "burst":
        start = draw.randint(1, n - extra)
        claims = list(range(start, start + extra))
        where[start:start + extra] = [draw.choice(where)] * extra
    else:
        claims = draw.sample(range(1, n), extra)
    origin = [i == 0 or i in claims for i in range(n)]
    ignored = [forger in ("unfollowed", "burst") and i in claims for i in range(n)]
    source, heard = [], []
    for i in range(n):
        source.append(-1 if origin[i] else draw.choice(heard))
        if not ignored[i]:
            heard.append(i)
    return times, where, source


def five(task):
    """N, U, H_G, H_S and the fastest rise of origins between two windows of ten minutes."""
    times, where, source = claimed(*task)
    root = []
    for i, s in enumerate(source):
        root.append(i if s < 0 else root[s])
    windows = [len({r for r, t in zip(root, times) if int(t // 10) == w}) for w in range(6)]
    return [len(times), len(set(root)), bits([where.count(d) for d in DEPARTMENTS]) / 3,
            bits([root.count(r) for r in set(root)]),
            max(b - a for a, b in zip(windows, windows[1:])) / 10]


def separation(pool, seed, size):
    """Rows of separation.csv without the intervals."""
    out = []
    for extra in (1, 3, 10):
        found = {f: np.array(pool.map(five, [(s, extra, f) for s in range(seed, seed + size)],
                                      chunksize=50)).round(12)
                 for f in (None, "careful", "unfollowed", "burst")}
        for forger in ("careful", "unfollowed", "burst"):
            for j, name in enumerate(("N", "U", "H_G", "H_S", "V")):
                a, b = found[forger][:, j], found[None][:, j]
                wins = (a[:, None] > b).mean() + (a[:, None] == b).mean() / 2
                out.append({"invented": extra, "forger": forger, "measure": name, "chance": wins,
                            "mean_forged": a.mean(), "mean_real": b.mean()})
    return out
