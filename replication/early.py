"""Second implementation of EXP-10. Imports nothing from k0shield; same draws, other code."""

import random

import numpy as np

from replication.origins import bits, logistic, moments, smallest

CYBER = dict(places="ABCDEFGH", end=60, lag=10, slow=(5, 30), lost=0.3, faked=0.02, worse=0.10,
             kinds=dict(campaign=(20, 160), echo=(5, 120), quiet=(0, 9), newsletter=(20, 160)))
INFORMATION = dict(places="ABCDE", end=72, lag=12, slow=(10, 40), lost=0.6, faked=0.05, worse=0.15,
                   kinds=dict(event=(30, 300), rumour=(10, 240), small=(0, 15), forged=(10, 240)))
WORLDS = {"cyber": CYBER, "information": INFORMATION}
COPIES = {"echo": (10, 2), "rumour": (20, 3), "forged": (20, 3)}       # early reports, extra origins
SHARES = {"quiet": (1, 1), "small": (0.5, 0.5), "event": (0.05, 0.3)}


def records(seed, name, kind, faked):
    world, draw = WORLDS[name], random.Random(f"exp10/{name}/{kind}/{seed}")
    n = draw.randint(*world["kinds"][kind])
    scale, times = draw.uniform(*world["slow"]), []
    while len(times) < n:
        t = draw.expovariate(1 / scale)
        times += [t] if t < world["end"] else []
    times.sort()
    places = draw.sample(world["places"], draw.randint(2, len(world["places"])))
    if kind in COPIES:
        early, extra = COPIES[kind]
        true = [draw.randrange(min(n, early)) for _ in range(draw.randint(0, extra))]
        if kind == "forged":
            true += draw.sample(range(n), min(n, 10))
    else:
        low, high = SHARES.get(kind, (0.2, 0.8))
        share = low if low == high else draw.uniform(low, high)
        true = [i for i in range(n) if draw.random() < share]
    true, where, source = {0, *true}, [], []
    for i in range(n):
        where.append(draw.choice(places))
        copied = draw.randrange(i) if i else -1
        lost, false = draw.random() < world["lost"], draw.random() < faked
        source.append(-2 if lost else -1 if i in true or false else copied)
    return times, where, source


def steps(task):
    """N, its rise, H_G, U, H_S and the rises of origins and groups, at the end of each step."""
    world, (times, where, source) = WORLDS[task[1]], records(*task)
    root, groups, known, totals = [], {}, {}, [(0, 0, 0)] * world["lag"]
    out, i = [], 0
    for step in range(1, world["end"] + 1):
        while i < len(times) and times[i] < step:
            root.append(i if source[i] < 0 else root[source[i]])
            groups[where[i]] = groups.get(where[i], 0) + 1
            if source[root[i]] == -1:
                known[root[i]] = known.get(root[i], 0) + 1
            i += 1
        totals.append((i, len(known), len(groups)))
        rise = [(b - a) / world["lag"] for a, b in zip(totals[step - 1], totals[-1])]
        out.append([i, rise[0], bits(groups.values()) / np.log2(len(world["places"])), len(known),
                    bits(known.values()), rise[1], rise[2]])
    return out


def early(pool, seed, size):
    """Rows of early.csv without the intervals."""
    def values(stage, name, kind, faked):
        first = seed + 100000 * stage
        return np.array(pool.map(steps, [(s, name, kind, faked) for s in range(first, first + size)],
                                 chunksize=50))
    out, held = [], {}
    for name, world in WORLDS.items():
        good, *bad, apart = world["kinds"]
        learn = [values(0, name, k, world["faked"])[:, 4::5].reshape(-1, 7) for k in (good, *bad)]
        x, y = np.concatenate(learn), np.repeat([1.0, 0.0, 0.0], [len(v) for v in learn])
        volume, ours = logistic(x[:, :3], y), logistic(x[:, 3:], y)

        def highest(v, volume=volume, ours=ours):
            scores = np.stack([v[:, :, 0], volume(v[:, :, :3]), v[:, :, 3], ours(v[:, :, 3:])], axis=2)
            return np.maximum.accumulate(scores, axis=1)
        calm = np.concatenate([highest(values(1, name, k, world["faked"]))[:, -1] for k in bad])
        limit = np.array([smallest(column, 25) for column in calm.T])
        rounds = [("same", world["faked"], highest, limit), ("worse", world["worse"], highest, limit)]
        if name == "cyber":
            held = {"highest": highest, "limit": limit}
        else:
            rounds.append(("limits of cyber", world["faked"], held["highest"], held["limit"]))
        for quality, faked, score, limits in rounds:
            end = world["end"]
            left = {k: (score(values(2, name, k, faked)) > limits).sum(axis=1) - 1
                    for k in world["kinds"]}                      # steps left, -1 for never
            for j, column in enumerate(("N", "volume model", "U", "U, H_S, V")):
                rate = {k: float((v[:, j] >= 0).mean()) for k, v in left.items()}
                mine, reference = left[good][:, j], left[good][:, 0]
                both = (mine >= 0) & (reference >= 0)
                out.append({"domain": name, "quality": quality, "score": column,
                            "limit": float(limits[j]), "detected": rate[good],
                            "missed": int((mine < 0).sum()),
                            "false_alarms": sum(rate[k] for k in bad) / 2,
                            **{f"rings_{i}": rate[k] for i, k in enumerate((*bad, apart), 1)},
                            "detected_minus_N": rate[good] - float((reference >= 0).mean()),
                            "both": int(both.sum()),
                            "lead": float((mine - reference)[both].mean()),
                            "saved": float((np.maximum(mine, 0) - np.maximum(reference, 0)).mean())})
            assert max(v.max() for v in left.values()) < end
    return out
