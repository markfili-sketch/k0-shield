"""EXP-1, runs: networks, their measures, and the spreading they allow.

python experiments/exp1_run.py results/exp1-pilot --seed 100000 --sizes 600 200 200 200
"""

import argparse
import csv
import gzip
import io
import json
import random
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from k0shield.measures import B3, adjacency, algebraic, classic
from k0shield.networks import GenerationError, grouped
from k0shield.threshold import run_batch

FAMILIES = {
    "lattice": {},
    "random": {"start": "random"},
    "unequal": {"sizes": (20, 40, 60, 80)},
    "degrees": {"degrees": (6, 10, 6, 10)},
}
STARTS = 512                  # starting positions per network, balanced over groups
SETTINGS = {"k2s3": (2, 3), "k2s5": (2, 5), "k3s10": (3, 10)}
SINGLE = 4                    # single runs kept per network for the second question
RUN_COLUMNS = ("graph", "active_0", "active_1", "active_2", "out_2", "start_ties",
               "start_common", "start_triangles", "outside")


def starting_positions(rng, groups, count):
    """Columns of distinct starters, all in one group, groups in rotation."""
    groups = np.asarray(groups)
    members = [np.flatnonzero(groups == g) for g in range(groups.max() + 1)]
    active = np.zeros((len(groups), STARTS), dtype=bool)
    origin = np.arange(STARTS) % len(members)
    for c in range(STARTS):
        active[rng.choice(members[origin[c]], count, replace=False), c] = True
    return active, origin


def one(task):
    seed, family = task
    draw = random.Random(f"design/{seed}")
    share, inner = draw.uniform(0.02, 0.70), draw.choice((0.0, draw.uniform(0, 0.8)))
    row = {"graph": seed, "family": family, "share": share, "inner": inner}
    try:
        net = grouped(seed, share, inner, **FAMILIES[family])
    except GenerationError as error:
        return row | {"error": str(error)}, []
    a = adjacency(net.n, net.edges)
    row |= classic(a, net.groups) | algebraic(a)
    rng, groups, runs = np.random.default_rng([seed, 1]), np.asarray(net.groups), []
    for name, (k, count) in SETTINGS.items():
        active, origin = starting_positions(rng, net.groups, count)
        when = run_batch(a, active, k)
        foreign = groups[:, None] != origin[None, :]
        outside = ((when >= 0) & foreign).sum(axis=0) / foreign.sum(axis=0)
        row[f"cascade_{name}"] = float((outside >= 0.5).mean())
        row[f"outside_{name}"] = float(outside.mean())
        if name == "k2s5":
            triangles = np.einsum("ij,jk,ki->i", a, a, a) // 2
            for c in range(SINGLE):
                s = np.flatnonzero(active[:, c])
                early = [int(((when[:, c] >= 0) & (when[:, c] <= t)).sum()) for t in range(3)]
                out = int((((when[:, c] >= 0) & (when[:, c] <= 2)) & foreign[:, c]).sum())
                shared = int((a[s].sum(axis=0) >= 2).sum())
                runs.append(dict(zip(RUN_COLUMNS, [
                    seed, *early, out, int(a[np.ix_(s, s)].sum()) // 2, shared,
                    int(triangles[s].sum()), round(float(outside[c]), 6)])))
    return row, runs


def write(path, columns, rows):
    """Deterministic gzip: the same rows always give the same bytes."""
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, columns, lineterminator="\n", restval="")
    writer.writeheader()
    writer.writerows({k: format(v, ".10g") if isinstance(v, float) else v for k, v in r.items()}
                     for r in rows)
    with open(path, "wb") as raw, gzip.GzipFile("", "wb", 9, raw, mtime=0) as out:
        out.write(text.getvalue().encode())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--sizes", type=int, nargs=4, required=True, metavar="N",
                        help=" ".join(FAMILIES))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    tasks, seed = [], args.seed
    for family, size in zip(FAMILIES, args.sizes):
        tasks += [(seed + i, family) for i in range(size)]
        seed += 10000
    with Pool(args.workers) as pool:
        done = pool.map(one, tasks, chunksize=8)
    args.out.mkdir(parents=True, exist_ok=True)
    outcomes = [f"{kind}_{name}" for name in SETTINGS for kind in ("cascade", "outside")]
    write(args.out / "graphs.csv.gz",
          ["graph", "family", "share", "inner", *B3, *outcomes, "error"], [r for r, _ in done])
    write(args.out / "runs.csv.gz", RUN_COLUMNS, [r for _, rs in done for r in rs])
    (args.out / "manifest.json").write_text(json.dumps({
        "seed": args.seed, "sizes": dict(zip(FAMILIES, args.sizes)), "starts": STARTS,
        "networks": len(done), "errors": sum("error" in r for r, _ in done),
        "runs": len(done) * STARTS * len(SETTINGS)}, indent=2) + "\n")


if __name__ == "__main__":
    main()
