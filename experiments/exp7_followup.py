"""EXP-7, exploratory: what happens to the people who do not check?

Written after seeing the main results. A cascade means half of ALL outsiders. With one origin no
checker ever shares, so with half of the people checking that count is almost impossible, however far
the echo goes among the others. Here the same runs are measured among those who do not check.

python experiments/exp7_followup.py results/exp7-main
"""

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from common import MIXES, interval, save_json, save_table
from exp7_run import NETWORKS, ORDERS, SHARES, one

from k0shield.topologies import hears


def free(seed):
    """Reached share of the outsiders who do not check, one origin, 0 to 90% of checkers."""
    data, out = one(seed)[:, :, :, :, 0, :10], []
    for i, share in enumerate(SHARES):
        for j, build in enumerate(NETWORKS.values()):
            net = build(seed, share)
            away = np.asarray(net.groups) != seed % 4
            rng = np.random.default_rng([seed, 7])
            rng.choice(np.flatnonzero(~away), 5, replace=False)
            luck = rng.random(net.n)
            for o, order in enumerate((np.argsort(luck), np.lexsort((luck, -hears(net).sum(axis=1))))):
                left = [away[order[net.n * t // 10:]].sum() for t in range(10)]
                out.append(data[i, j, :, o] * away.sum() / left)
    return np.array(out).reshape(len(SHARES), len(NETWORKS), len(ORDERS), len(MIXES), 10)


def main():
    folder = Path(sys.argv[1])
    report = json.loads((folder / "analysis.json").read_text())
    with Pool(4) as pool:
        data = np.array(pool.map(free, range(report["seed"], report["seed"] + report["sets"]), chunksize=4))
    assert data.max() <= 100 + 1e-9
    half, rows, rng = 100.0 * (data >= 50), [], np.random.default_rng([report["seed"], 1])
    fewest = {}
    for i, share in enumerate(SHARES):
        for j, net in enumerate(NETWORKS):
            for o, order in enumerate(ORDERS):
                for m, mix in enumerate(MIXES):
                    cell = half[:, i, j, o, m]
                    rows += [{"cross_share": share, "network": net, "thresholds": mix, "order": order,
                              "checkers": 10 * t, "mean reached": data[:, i, j, o, m, t].mean(),
                              "half reached": cell[:, t].mean()} for t in range(10)]
                    fewest[f"{share} {net} {mix} {order}"] = next(
                        (10 * t for t in range(10) if cell[:, t:].mean(axis=0).max() <= 5), 100)
    save_table(folder / "followup.csv", rows)
    mid = SHARES.index(0.20)
    save_json(folder / "followup.json", {
        "status": "exploratory, written after the main results",
        "checkers until at most 5% of echoes reach half of those who do not check": fewest,
        "mean reached at 20% cross, half check, random order": {
            f"{net} {mix}": interval(data[:, mid, j, 0, m, 5], rng)
            for j, net in enumerate(NETWORKS) for m, mix in enumerate(MIXES)}})


if __name__ == "__main__":
    main()
