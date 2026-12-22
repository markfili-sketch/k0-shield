"""EXP-7: do checkers still stop an echo when people and networks are uneven, and at what cost?

python experiments/exp7_run.py build/exp7 --seed 1400000 --size 1000
"""

import argparse
import os
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from common import MIXES, interval, outside, save_json, save_table, thresholds

from k0shield.networks import grouped
from k0shield.threshold import run_batch
from k0shield.topologies import hears, uneven

SHARES = (0.10, 0.20, 0.50)
NETWORKS = {
    "lattice": lambda seed, share: grouped(seed, share),                   # as in EXP-3
    "random": lambda seed, share: grouped(seed, share, start="random"),    # equal numbers of ties
    "uneven": lambda seed, share: uneven(seed, share, 0.8),                # unequal numbers
}
ORIGINS = (1, 5)
ORDERS = ("random", "most ties first")
TENTHS = range(11)
STARTERS, ASKED = 5, 2        # a checker asks for two distinct origins, whatever the threshold


def one(seed):
    """Share reached outside the first group: an array share x network x mix x order x origins x tenths."""
    out = []
    for share in SHARES:
        for build in NETWORKS.values():
            net = build(seed, share)
            a, groups, home = hears(net), np.asarray(net.groups), seed % 4
            rng = np.random.default_rng([seed, 7])
            first = rng.choice(np.flatnonzero(groups == home), STARTERS, replace=False)
            luck, easy = rng.random(net.n), rng.random((net.n, 1))
            orders = (np.argsort(luck), np.lexsort((luck, -a.sum(axis=1))))
            columns = [(mix, order, origins, tenth) for mix in MIXES for order in orders
                       for origins in ORIGINS for tenth in TENTHS]
            active = np.zeros((net.n, len(columns)), dtype=bool)
            active[first] = True
            k = np.empty(active.shape, dtype=int)
            masks, checkers = np.zeros(active.shape, dtype=int), np.zeros(active.shape, dtype=bool)
            for c, (mix, order, origins, tenth) in enumerate(columns):
                k[:, c] = thresholds(easy, mix)[:, 0]
                masks[first, c] = 1 << (np.arange(STARTERS) % origins)
                checkers[order[:net.n * tenth // 10], c] = True
            when = run_batch(a, active, k, masks, checkers, ASKED)
            out.append(100 * outside(when, groups, np.full(len(columns), home)))
    return np.array(out).reshape(len(SHARES), len(NETWORKS), len(MIXES), len(ORDERS),
                                 len(ORIGINS), len(TENTHS))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True)
    args = parser.parse_args()
    with Pool(4) as pool:
        data = np.array(pool.map(one, range(args.seed, args.seed + args.size), chunksize=4))
    cascade = 100.0 * (data >= 50)
    # Proved in docs/model.md: one origin and everybody checks, nobody else shares.
    assert (data[..., 0, 10] == 0).all()
    # With threshold 2 for everybody and five origins, checkers change nothing.
    assert (data[:, :, :, 0, :, 1] == data[:, :, :, 0, :, 1, :1]).all()
    rows = [{"cross_share": share, "network": net, "thresholds": mix, "order": order,
             "origins": origins, "checkers": 10 * t,
             "cascades": cascade[:, i, j, m, o, r, t].mean(),
             "outside": data[:, i, j, m, o, r, t].mean()}
            for i, share in enumerate(SHARES) for j, net in enumerate(NETWORKS)
            for m, mix in enumerate(MIXES) for o, order in enumerate(ORDERS)
            for r, origins in enumerate(ORIGINS) for t in TENTHS]
    args.out.mkdir(parents=True, exist_ok=True)
    save_table(args.out / "curves.csv", rows)
    rng = np.random.default_rng([args.seed, 0])

    def at(share, net, mix, order, origins, tenth):
        return cascade[:, SHARES.index(share), list(NETWORKS).index(net), list(MIXES).index(mix),
                       ORDERS.index(order), ORIGINS.index(origins), tenth]

    difference = lambda one, two: interval(at(*one) - at(*two), rng, 1 - 0.05 / 4)
    report = {"seed": args.seed, "sets": args.size, "primary": {
        "H1 echo, 20% check, uneven ties: most ties first - random order": difference(
            (0.20, "uneven", "same", "most ties first", 1, 2), (0.20, "uneven", "same", "random", 1, 2)),
        "H2 echo, 40% check: strong mix - same threshold": difference(
            (0.20, "random", "strong", "random", 1, 4), (0.20, "random", "same", "random", 1, 4)),
        "H3 echo, 40% check: uneven - equal ties": difference(
            (0.20, "uneven", "same", "random", 1, 4), (0.20, "random", "same", "random", 1, 4)),
        "H4 true message lost, strong mix, everybody checks": difference(
            (0.50, "random", "strong", "random", 5, 0), (0.50, "random", "strong", "random", 5, 10))}}
    # Fewest checkers, in tenths, that leave at most 5% of cascades, one origin, random order.
    report["checkers for at most 5% of echoes"] = {
        f"{share} {net} {mix} {order}": next((10 * t for t in TENTHS
                                      if cascade[:, i, j, m, o, 0, t:].mean(axis=0).max() <= 5), None)
        for i, share in enumerate(SHARES) for j, net in enumerate(NETWORKS)
        for m, mix in enumerate(MIXES) for o, order in enumerate(ORDERS)}
    save_json(args.out / "analysis.json", report)


if __name__ == "__main__":
    main()
