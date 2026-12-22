"""EXP-6: triangles and distance, one at a time.

python experiments/exp6_run.py build/exp6 --seed 3000000 --size 300
"""

import argparse
import os
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from common import interval, outside, save_json, save_table, starters

from k0shield.measures import classic
from k0shield.networks import GenerationError, grouped
from k0shield.threshold import run_batch
from k0shield.topologies import hears, steer

# For each cross-group share: triangles inside groups (few, many), mean distance (short, long).
GOALS = {0.10: ((200, 350), (3.18, 3.32)), 0.20: ((140, 260), (2.94, 3.01))}
CELLS = [(t, d) for t in (0, 1) for d in (0, 1)]
SETTINGS = {"k2s3": (2, 3), "k2s5": (2, 5)}
STARTS = 512


def one(task):
    seed, share = task
    rows = []
    try:
        base = grouped(seed, share)
        nets = [steer(base, f"{seed}/{t}{d}", GOALS[share][0][t], GOALS[share][1][d])
                for t, d in CELLS]
    except GenerationError as error:
        return [{"set": seed, "share": share, "error": str(error)}]
    for (t, d), net in zip(CELLS, nets):
        a = hears(net)
        row = {"set": seed, "share": share, "many_triangles": t, "long_distance": d}
        row |= classic(a, net.groups)
        for name, (k, count) in SETTINGS.items():
            # The same starters in the four networks of a set.
            active, home = starters(np.random.default_rng([seed, 6]), net.groups, count, STARTS)
            reached = outside(run_batch(a, active, k), net.groups, home)
            row[f"cascade_{name}"] = float(100 * (reached >= 0.5).mean())
            row[f"outside_{name}"] = float(100 * reached.mean())
        rows.append(row)
    return rows


def effects(rows, outcome, rng, level):
    """Effect of one factor averaged over the other, and their interaction, within sets."""
    cell = {c: np.array([r[outcome] for r in rows
                         if (r["many_triangles"], r["long_distance"]) == c]) for c in CELLS}
    return {
        "cells": {f"triangles {t}, distance {d}": cell[t, d].mean() for t, d in CELLS},
        "more triangles": interval((cell[1, 0] + cell[1, 1] - cell[0, 0] - cell[0, 1]) / 2, rng, level),
        "longer distance": interval((cell[0, 1] + cell[1, 1] - cell[0, 0] - cell[1, 0]) / 2, rng, level),
        "interaction": interval(cell[1, 1] - cell[1, 0] - cell[0, 1] + cell[0, 0], rng, level)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True, help="sets for each share")
    args = parser.parse_args()
    tasks = [(args.seed + 100000 * i + s, share) for i, share in enumerate(GOALS)
             for s in range(args.size)]
    with Pool(4) as pool:
        done = pool.map(one, tasks, chunksize=2)
    rows = [r for rs in done for r in rs]
    args.out.mkdir(parents=True, exist_ok=True)
    save_table(args.out / "networks.csv.gz", rows)
    rng, report = np.random.default_rng([args.seed, 0]), {"seed": args.seed, "sets": args.size}
    for share in GOALS:
        good = [r for r in rows if r["share"] == share and "error" not in r]
        report[f"share {share}"] = {
            "failed sets": sum("error" in r and r["share"] == share for r in rows),
            # Four main effects in all: level 1 - 0.05 / 4.
            "primary cascade_k2s3": effects(good, "cascade_k2s3", rng, 0.9875),
            "cascade_k2s5": effects(good, "cascade_k2s5", rng, 0.95),
            "what changed": {m: effects(good, m, rng, 0.95) for m in
                             ("triangles_inside", "mean_distance", "transitivity", "squares",
                              "diameter", "wide_pairs", "lambda_2")}}
    save_json(args.out / "analysis.json", report)


if __name__ == "__main__":
    main()
