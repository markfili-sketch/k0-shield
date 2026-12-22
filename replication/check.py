"""Checks the saved results against the second implementations.

python -m replication.check algebra results/exp1-main [networks]
python -m replication.check spread results/exp1-main [networks]
python -m replication.check checkers results/exp3-main [networks]
python -m replication.check detection results/exp2-main
python -m replication.check separation results/exp4-main
python -m replication.check early results/exp10-main

Networks are rebuilt with the project's generator, then checked by properties. Spreading and
algebra are recomputed with replication/ only. Starting positions repeat the declared recipe.
"""

import csv
import gzip
import json
import os
import random
import sys
from math import exp, isclose
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")     # four processes, one thread each

import numpy as np

from k0shield.networks import grouped
from replication.algebra import modulo
from replication.early import early
from replication.origins import detection, separation
from replication.spread import spread

FAMILIES = {"lattice": {}, "random": {"start": "random"}, "unequal": {"sizes": (20, 40, 60, 80)},
            "degrees": {"degrees": (6, 10, 6, 10)}}
PRIMES = (2147483629, 2147483587)


def rows_of(path):
    with gzip.open(path, "rt") as file:
        return [r for r in csv.DictReader(file) if not r["error"]]


def rebuild(row):
    seed, family = int(row["graph"]), row["family"]
    draw = random.Random(f"design/{seed}")
    share, inner = draw.uniform(0.02, 0.70), draw.choice((0.0, draw.uniform(0, 0.8)))
    net = grouped(seed, share, inner, **FAMILIES[family])
    degree = np.bincount(np.array(net.edges).ravel(), minlength=net.n)
    expected = [(6, 10, 6, 10)[g] if family == "degrees" else 8 for g in net.groups]
    assert degree.tolist() == expected, "wrong degrees"
    assert len(set(net.edges)) == len(net.edges) == 800
    cross = np.mean([net.groups[i] != net.groups[j] for i, j in net.edges])
    assert abs(cross - share) <= 0.003 and isclose(cross, float(row["cross_share"]))
    return net


def algebra(row):
    net = rebuild(row)
    m = np.eye(net.n, dtype=np.int64)
    for i, j in net.edges:
        m[i, j] = m[j, i] = -1
    # Rank modulo p gives the number of factors divisible by p, if there is no free part.
    assert row["k0_free_rank"] == "0"
    determinants = [modulo(m, p) for p in PRIMES]
    assert any(d for _, d in determinants), "singular modulo both primes"
    for p in (2, 3, 7):
        assert net.n - modulo(m, p)[0] == int(row[f"k0_rank_{p}"]), "rank"
    # The saved logarithm is checked against the determinant in floating point.
    sign, log = np.linalg.slogdet(m.astype(float))
    assert isclose(log, float(row["k0_log_order"]), rel_tol=1e-8), "order"
    return 1


def spreading(row):
    net = rebuild(row)
    groups = np.asarray(net.groups)
    rng, members = np.random.default_rng([int(row["graph"]), 1]), [
        np.flatnonzero(groups == g) for g in range(4)]
    for name, k, count in (("k2s3", 2, 3), ("k2s5", 2, 5), ("k3s10", 3, 10)):
        shares = []
        for c in range(512):
            starters = rng.choice(members[c % 4], count, replace=False).tolist()
            when = np.array(spread(net.n, net.edges, starters, k))
            shares.append((when[groups != c % 4] >= 0).mean())
        assert isclose(np.mean(shares), float(row[f"outside_{name}"]), rel_tol=1e-9), name
        assert isclose(np.mean(np.array(shares) >= 0.5), float(row[f"cascade_{name}"])), name
    return 1


def checker_runs(seed):
    """Cascades of one set of EXP-3 for every setting, in the order of curves.csv."""
    out = []
    for share in (0.10, 0.20, 0.50):
        net = grouped(seed, share)
        groups, home = np.asarray(net.groups), seed % 4
        rng = np.random.default_rng([seed, 3])
        starters = rng.choice(np.flatnonzero(groups == home), 5, replace=False).tolist()
        luck = rng.random(net.n)
        cross = [sum(groups[i] != groups[j] for i, j in net.edges if v in (i, j))
                 for v in range(net.n)]
        orders = (sorted(range(net.n), key=lambda v: luck[v]),
                  sorted(range(net.n), key=lambda v: (-cross[v], luck[v])))
        for order in orders:
            for count in (1, 2, 5):
                origins = {s: i % count for i, s in enumerate(starters)}
                for tenth in range(11):
                    when = np.array(spread(net.n, net.edges, starters, 2, origins,
                                           set(order[:20 * tenth])))
                    out.append(100 * (when[groups != home] >= 0).mean())
    return out


TABLES = {"detection": (detection, 500000, 1000), "separation": (separation, 900000, 1000),
          "early": (early, 1500000, 2000)}
SLACK = {"both_detected": 3, "minutes_earlier_than_N": 0.2, "limit": 0.03}


def table(pool, what, folder):
    """EXP-2, EXP-4 and EXP-10: every saved number except the bootstrap intervals."""
    function, seed, size = TABLES[what]
    with open(folder / f"{what}.csv") as file:
        saved = list(csv.DictReader(file))
    compared, widest = 0, 0.0
    for a, b in zip(saved, function(pool, seed, size), strict=True):
        for name, value in b.items():
            if isinstance(value, str) or a[name] == "":
                assert a[name] == value, (name, a, b)
            elif a.get("score") == "all":
                # EXP-2 stopped its solver early: the two models differ a little.
                gap = abs(float(a[name]) - value)
                assert gap <= SLACK.get(name, 0.01), (name, a, b)
                if name in ("detected", "false_alarms", "echo", "quiet", "newsletter"):
                    widest = max(widest, gap)
            else:
                assert isclose(float(a[name]), value, rel_tol=1e-5, abs_tol=1e-9), (name, a, b)
            compared += 1
    print(f"{what}: {compared} numbers agree with {folder}"
          + (f", alarm rates of the model within {100 * widest:.1f} points" if widest else ""))


def main():
    what, folder = sys.argv[1], Path(sys.argv[2])
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    with Pool(4) as pool:
        if what == "checkers":
            start = json.loads((folder / "analysis.json").read_text())["seed"]
            with open(folder / "curves.csv") as file:
                saved = [(float(r["cascades"]), float(r["outside"])) for r in csv.DictReader(file)]
            data = np.array(pool.map(checker_runs, range(start, start + limit), chunksize=2))
            found = zip((100 * (data >= 50)).mean(axis=0), data.mean(axis=0))
            for a, b in zip(saved, found, strict=True):
                assert np.allclose(a, b, rtol=1e-5, atol=1e-5), (a, b)
            print(f"{data.size} runs agree with {folder}")
        elif what in TABLES:
            table(pool, what, folder)
        else:
            rows = rows_of(folder / "graphs.csv.gz")
            rows = rows[::max(1, len(rows) // limit)][:limit] if limit else rows
            done = sum(pool.map({"algebra": algebra, "spread": spreading}[what], rows, chunksize=4))
            print(f"{what}: {done} networks agree with {folder}")


if __name__ == "__main__":
    main()
