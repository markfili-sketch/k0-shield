"""EXP-4: can the six measures tell invented origins from real confirmation?

python experiments/exp4_run.py results/exp4-main --seed 900000 --size 1000
"""

import argparse
import csv
import random
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from k0shield.episodes import GROUPS, MINUTES
from k0shield.provenance import Event, Stream

INVENTED = (1, 3, 10)
FORGERS = ("careful", "unfollowed", "burst")
MEASURES = ("N", "U", "H_G", "H_S", "V")
WINDOW = 10
DRAWS = 1000


def base(rng):
    """Size, times and departments, drawn as in EXP-2."""
    n, scale, times = rng.randint(20, 120), rng.uniform(5, 30), []
    while len(times) < n:
        t = rng.expovariate(1 / scale)
        if t < MINUTES:
            times.append(t)
    active = rng.sample(GROUPS, rng.randint(2, 8))
    return sorted(times), [rng.choice(active) for _ in range(n)]


def stream(seed, extra, forger=None):
    """What the records show: one first origin plus `extra` origins, real or invented.

    None         real: other people received the email and are repeated like anybody else
    careful      invented, and placed exactly as real ones would be
    unfollowed   invented at random times, but nobody repeats them
    burst        invented one after the other, in one department, and nobody repeats them
    """
    rng = random.Random(f"exp4/{seed}/{extra}/{forger}")
    times, groups = base(rng)
    n = len(times)
    if forger == "burst":
        first = rng.randint(1, n - extra)
        chosen, place = set(range(first, first + extra)), rng.choice(groups)
        for i in chosen:
            groups[i] = place
    else:
        chosen = set(rng.sample(range(1, n), extra))
    silent = chosen if forger in ("unfollowed", "burst") else set()
    return [Event(str(i), times[i], groups[i], None if i == 0 or i in chosen else
                  str(rng.choice([j for j in range(i) if j not in silent]))) for i in range(n)]


def values(task):
    s = Stream(stream(*task), GROUPS)
    m, speed, before = s.measure(0, MINUTES), [], None
    for start in range(0, MINUTES, WINDOW):
        v = s.measure(start, start + WINDOW, previous=before)["V"].value
        speed += [v[0]] if v else []
        before = (start, start + WINDOW)
    # V: the fastest rise of origins between two windows. C has no links to grade: missing.
    return [m[k].value for k in MEASURES[:4]] + [max(speed)]


def chance(forged, real):
    """Chance that a forged episode has the higher value, ties count half. 0.5 is blind."""
    both = np.sort(real)
    return float((np.searchsorted(both, forged, "left")
                  + np.searchsorted(both, forged, "right")).mean() / 2 / len(real))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    rng, rows = np.random.default_rng(args.seed), []
    with Pool(args.workers) as pool:
        for extra in INVENTED:
            found = {f: np.array(pool.map(values, [(args.seed + i, extra, f) for i in
                                                   range(args.size)], chunksize=50))
                     for f in (None, *FORGERS)}
            for forger in FORGERS:
                for j, name in enumerate(MEASURES):
                    a, b = found[forger][:, j], found[None][:, j]
                    pick = lambda x: x[rng.integers(len(x), size=len(x))]
                    low, high = np.quantile([chance(pick(a), pick(b)) for _ in range(DRAWS)],
                                            [0.025, 0.975])
                    rows.append({"invented": extra, "forger": forger, "measure": name,
                                 "chance": chance(a, b), "low": low, "high": high,
                                 "mean_forged": a.mean(), "mean_real": b.mean()})
    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "separation.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: format(float(v), ".6g") if isinstance(v, float) else v
                          for k, v in r.items()} for r in rows)


if __name__ == "__main__":
    main()
