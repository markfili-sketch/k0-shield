"""EXP-3: how many people must check origins to stop an echo, and which ones?

python experiments/exp3_run.py results/exp3-main --seed 700000 --size 1000
"""

import argparse
import csv
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from k0shield.measures import adjacency
from k0shield.networks import grouped
from k0shield.threshold import run_batch

K, STARTERS = 2, 5
SHARES = (0.10, 0.20, 0.50)
ORIGINS = (1, 2, 5)                       # distinct origins behind the five starters
CHECKING = tuple(i / 10 for i in range(11))
PLACES = ("random", "bridges")            # who checks first
DRAWS = 10000


def one(seed):
    """Outcomes [share, place, origins, checking]: cascade, share outside, origins per sharer."""
    out = np.zeros((len(SHARES), len(PLACES), len(ORIGINS), len(CHECKING), 2))
    for x, share in enumerate(SHARES):
        net = grouped(seed, share)
        a, groups = adjacency(net.n, net.edges), np.asarray(net.groups)
        rng = np.random.default_rng([seed, 3])
        home = seed % 4
        starters = rng.choice(np.flatnonzero(groups == home), STARTERS, replace=False)
        luck = rng.random(net.n)
        cross = (a * (groups[:, None] != groups[None, :])).sum(axis=1)
        order = {"random": np.argsort(luck), "bridges": np.lexsort((luck, -cross))}
        columns = len(PLACES) * len(ORIGINS) * len(CHECKING)
        active = np.zeros((net.n, columns), dtype=bool)
        active[starters] = True
        masks, checkers = np.zeros((net.n, columns), dtype=np.int64), np.zeros_like(active)
        cells = list(np.ndindex(len(PLACES), len(ORIGINS), len(CHECKING)))
        for c, (p, o, q) in enumerate(cells):
            masks[starters, c] = 1 << (np.arange(STARTERS) % ORIGINS[o])
            checkers[order[PLACES[p]][:round(CHECKING[q] * net.n)], c] = True
        when = run_batch(a, active, K, masks, checkers)
        outside = ((when >= 0) & (groups != home)[:, None]).sum(axis=0) / (groups != home).sum()
        for c, cell in enumerate(cells):
            out[(x, *cell)] = outside[c] >= 0.5, outside[c]
    return out


def interval(values, rng, level):
    draws = np.concatenate([values[rng.integers(len(values), size=(1000, len(values)))].mean(axis=1)
                            for _ in range(DRAWS // 1000)])
    tail = (1 - level) / 2
    return [float(values.mean()), *map(float, np.quantile(draws, [tail, 1 - tail])), level]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        data = np.array(pool.map(one, range(args.seed, args.seed + args.size), chunksize=10))
    args.out.mkdir(parents=True, exist_ok=True)
    rows, error = [], lambda v: v.std(ddof=1) / len(v) ** 0.5
    for x, p, o, q in np.ndindex(data.shape[1:5]):
        cell = 100 * data[:, x, p, o, q]
        rows.append({"cross_share": SHARES[x], "checkers": PLACES[p], "origins": ORIGINS[o],
                     "checking": CHECKING[q], "cascades": cell[:, 0].mean(),
                     "cascades_se": error(cell[:, 0]), "outside": cell[:, 1].mean(),
                     "outside_se": error(cell[:, 1])})
    with open(args.out / "curves.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: format(v, ".6g") if isinstance(v, float) else v
                          for k, v in r.items()} for r in rows)
    rng, y = np.random.default_rng(args.seed), 100 * data[..., 0]
    at = lambda x, p, o, q: y[:, SHARES.index(x), PLACES.index(p), ORIGINS.index(o), CHECKING.index(q)]
    placing = lambda x, q: at(x, "random", 1, q) - at(x, "bridges", 1, q)
    second = lambda x: at(x, "random", 2, 1.0) - at(x, "random", 1, 1.0)
    # Three placement tests share the 5% error, one third each.
    tests = {f"bridges first: extra echoes stopped, {x:.0%} cross ties, {q:.0%} checking":
             interval(placing(x, q), rng, 1 - 0.05 / 3) for x, q in ((0.20, 0.3), (0.10, 0.1), (0.50, 0.3))}
    tests |= {f"cascades that a second origin restores, {x:.0%} cross ties, all checking":
              interval(second(x), rng, 0.95) for x in SHARES}
    (args.out / "analysis.json").write_text(json.dumps({
        "seed": args.seed, "networks": args.size * len(SHARES),
        "runs": int(data[..., 0].size),
        "largest cost with five origins":
            float(np.abs(y[:, :, :, 2, :] - y[:, :, :, 2, :1]).max()),
        "tests": {k: dict(zip(("mean", "low", "high", "level"), v)) for k, v in tests.items()}}, indent=2) + "\n")


if __name__ == "__main__":
    main()
