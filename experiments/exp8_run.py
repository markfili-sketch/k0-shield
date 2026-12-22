"""EXP-8: reversible sharing. How few people light a message, and how many must stop to end it?

python experiments/exp8_run.py build/exp8 --seed 1600000 --size 1000
"""

import argparse
import os
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from common import interval, save_json, save_table

from k0shield.networks import grouped
from k0shield.reversible import loop, run
from k0shield.topologies import hears

SHARES = (0.10, 0.20, 0.50)
RULES = ((2, 1), (2, 2), (3, 1), (3, 2), (3, 3))        # contacts needed to start, to go on
STARTERS = {2: 5, 3: 10}
STOP = [*range(0, 80, 5), *range(80, 101, 2)]  # percentage of people who stop
LEVEL = 1 - 0.05 / 4                            # four primary intervals
LEVELS = list(range(0, 81, 5))                  # people held in the loop


def one(task):
    seed, share = task
    net = grouped(seed, share)
    a, groups = hears(net), np.asarray(net.groups)
    rng, rows = np.random.default_rng([seed, 8]), []
    many = rng.choice(np.flatnonzero(groups == seed % 4), max(STARTERS.values()), replace=False)
    leaving, held = rng.permutation(net.n), rng.permutation(net.n)
    for on, off in RULES:
        source = np.zeros((net.n, 1), dtype=bool)
        source[many[:STARTERS[on]]] = True
        lit = run(a, source, on, off, pinned=source)
        row = {"set": seed, "share": share, "on": on, "off": off,
               "ever": 100 * lit.ever().mean(), "lit": 100 * lit.final().mean()}
        # The source stops and is free like everybody else.
        gone = lit.states[-1] & ~source
        after = run(a, gone, on, off)
        row["source stops"] = 100 * after.final().mean()
        # From a network where everybody shares, a random part stops: once, or for good.
        start = np.ones((net.n, len(STOP)), dtype=bool)
        for c, percent in enumerate(STOP):
            start[leaving[:net.n * percent // 100], c] = False
        back = run(a, start, on, off)
        row |= {f"once {p}": v for p, v in zip(STOP, 100 * back.final().mean(axis=0))}
        never = net.n + 1                       # a threshold nobody can meet
        away = run(a, start, np.where(start, on, never), np.where(start, off, never))
        row |= {f"for good {p}": v for p, v in zip(STOP, 100 * away.final().mean(axis=0))}
        up, down = loop(a, held[:, None], LEVELS, on, off)
        row |= {f"up {v}": 100 * x for v, x in zip(LEVELS, up[:, 0])}
        row |= {f"down {v}": 100 * x for v, x in zip(LEVELS, down[:, 0])}
        periods = np.concatenate([lit.period, after.period, back.period, away.period])
        assert set(periods) <= {1, 2}                                   # THM-21
        row["alternating"] = int((periods == 2).sum())
        rows.append(row)
    return rows


def first_always(rows, prefix, values, test, never):
    """For each row, the first value from which on the test always holds."""
    out = []
    for r in rows:
        good, first = [test(r[f"{prefix} {v}"]) for v in values], len(values)
        while first and good[first - 1]:
            first -= 1
        out.append(values[first] if first < len(values) else never)
    return np.array(out, dtype=float)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True)
    args = parser.parse_args()
    tasks = [(args.seed + 10000 * i + s, share) for i, share in enumerate(SHARES)
             for s in range(args.size)]
    with Pool(4) as pool:
        rows = [r for rs in pool.map(one, tasks, chunksize=4) for r in rs]
    args.out.mkdir(parents=True, exist_ok=True)
    save_table(args.out / "runs.csv.gz", rows)
    rng, curves = np.random.default_rng([args.seed, 0]), []
    report, needed = {"seed": args.seed, "sets": args.size, "primary": {}}, {}
    for share in SHARES:
        for on, off in RULES:
            some = [r for r in rows if (r["share"], r["on"], r["off"]) == (share, on, off)]
            names = [k for k in some[0] if k not in ("set", "share", "on", "off")]
            curves.append({"cross_share": share, "on": on, "off": off}
                          | {k: np.mean([r[k] for r in some]) for k in names})
            half = lambda name: 100 * np.array([r[name] >= 50 for r in some])
            low = lambda v: v < 50
            # Among the people who are left. When nobody is left, the message is over.
            some = [r | {f"left {p}": r[f"for good {p}"] * 100 / (100 - p) if p < 100 else 0.0
                         for p in STOP} for r in some]
            once = needed[share, on, off, "once"] = first_always(some, "once", STOP, low, None)
            good = needed[share, on, off, "for good"] = first_always(some, "left", STOP, low, None)
            report[f"share {share}, start {on}, go on {off}"] = {
                "once": interval(once, rng), "for good": interval(good, rng),
                "held to light": interval(first_always(some, "up", LEVELS, lambda v: v >= 50,
                                                       LEVELS[-1] + 5), rng),
                "lit by one group": half("lit").mean(),
                "still lit when the source stops": half("source stops").mean(),
                "still lit when nobody is held": half("down 0").mean(),
                "runs that alternate": sum(r["alternating"] for r in some)}
    difference = lambda one, two: interval(needed[0.20, *one] - needed[0.20, *two], rng, LEVEL)
    report["primary"] = {
        "H1 start 2, go on 2: once - for good": difference((2, 2, "once"), (2, 2, "for good")),
        "H2 start 3, go on 3: once - for good": difference((3, 3, "once"), (3, 3, "for good")),
        "H3 start 2, for good: go on 1 - go on 2": difference((2, 1, "for good"), (2, 2, "for good")),
        "H4 once: start 2, go on 2 - start 3, go on 3": difference((2, 2, "once"), (3, 3, "once"))}
    save_table(args.out / "curves.csv", curves)
    save_json(args.out / "analysis.json", report)


if __name__ == "__main__":
    main()
