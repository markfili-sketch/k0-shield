"""EXP-9 (Gate 2), runs: directed networks and networks with uneven degrees.

python experiments/exp9_run.py build/exp9 --seed 2000000 --size 4500 700
"""

import argparse
import json
import os
import random
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from common import outside, save_table, starters, thresholds

from k0shield import directed, measures
from k0shield.networks import GenerationError
from k0shield.threshold import run_batch
from k0shield.topologies import hears, uneven

UNEQUAL = (20, 40, 60, 80)
# regime -> family -> settings. The first family of each regime teaches and tests.
FAMILIES = {
    "directed": {"main": {}, "silent": {"silent": 30}, "unequal": {"sizes": UNEQUAL}},
    "uneven": {"main": {}, "unequal": {"sizes": UNEQUAL}},
}
SETTINGS = {"k2s3": (2, 3), "k2s5": (2, 5), "k3s10": (3, 10), "mixed": (None, 5)}
STARTS = 512


def design(seed, regime):
    draw = random.Random(f"gate2/{seed}")
    options = {"share": draw.uniform(0.02, 0.70), "spread": draw.uniform(0, 1),
               "closure": draw.uniform(0, 0.5)}
    if regime == "directed":
        options |= {"directed": True, "mutual": draw.uniform(0, 0.5)}
    return options


def parity(a, rng):
    """Instrument check. Rule: share when the number of sharing contacts plus an outside push is
    odd. Percentage of random pushes for which some state can stand still, found by elimination."""
    n = len(a)
    table = np.concatenate([(np.eye(n, dtype=np.int64) - a) % 2,
                            rng.integers(0, 2, size=(n, STARTS))], axis=1).astype(bool)
    rank = 0
    for c in range(n):
        rows = np.flatnonzero(table[rank:, c])
        if len(rows):
            table[[rank, rank + rows[0]]] = table[[rank + rows[0], rank]]
            others = np.flatnonzero(table[:, c])
            table[others[others != rank]] ^= table[rank]
            rank += 1
    return 100 * (~table[rank:, n:].any(axis=0)).mean()


def one(task):
    seed, regime, family = task
    options = design(seed, regime)
    row = {"graph": seed, "regime": regime, "family": family}
    row |= {k: v for k, v in options.items() if k != "directed"}
    try:
        net = uneven(seed, **options, **FAMILIES[regime][family])
    except GenerationError as error:
        return row | {"error": str(error)}
    a = hears(net)
    tools = directed if regime == "directed" else measures
    row |= tools.classic(a, net.groups) | tools.algebraic(a)
    rng = np.random.default_rng([seed, 9])
    for name, (k, count) in SETTINGS.items():
        active, home = starters(rng, net.groups, count, STARTS)
        own = k if k else thresholds(rng.random(active.shape), "strong")
        reached = outside(run_batch(a, active, own), net.groups, home)
        row[f"cascade_{name}"] = float(100 * (reached >= 0.5).mean())
        row[f"outside_{name}"] = float(100 * reached.mean())
    return row | {"parity": float(parity(a, rng))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, nargs=2, required=True, metavar=("MAIN", "OTHER"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    manifest, seed = {"seed": args.seed, "starts": STARTS, "networks": {}, "failed": {}}, args.seed
    with Pool(4) as pool:
        for regime, families in FAMILIES.items():
            rows = []
            for family in families:
                size = args.size[family != "main"]
                rows += pool.map(one, [(seed + s, regime, family) for s in range(size)], chunksize=8)
                manifest["networks"][f"{regime} {family}"] = size
                seed += 20000
            manifest["failed"][regime] = sum("error" in r for r in rows)
            save_table(args.out / f"{regime}.csv.gz", rows)
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")


if __name__ == "__main__":
    main()
