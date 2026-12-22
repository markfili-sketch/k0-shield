"""Checks the saved results of EXP-6 to EXP-9 against the second implementations.

python -m replication.check2 steered  results/exp6-main [sets]
python -m replication.check2 checkers results/exp7-main [sets]     compares with curves of all sets
python -m replication.check2 reversible results/exp8-main [networks]
python -m replication.check2 algebra  results/exp9-main [networks]
python -m replication.check2 spread   results/exp9-main [networks]

Networks are rebuilt with the project's generators, then checked by properties. Spreading, stopping,
algebra, starts and thresholds are written again here and in replication/, from docs/.
"""

import csv
import gzip
import json
import os
import random
import sys
from math import isclose, sqrt
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np

from k0shield.networks import grouped
from k0shield.topologies import steer, uneven
from replication.algebra import modulo
from replication.reversible import reversible, settled
from replication.spread import spread

BIG = (2147483629, 2147483587)
MIX = {"same": (0, 200), "mild": (20, 180), "strong": (50, 150)}       # first rank with 2, with 3


def close(a, b, what):
    assert isclose(float(a), float(b), rel_tol=2e-7, abs_tol=2e-7), (what, a, b)


def read(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else open(path)) as file:
        return [r for r in csv.DictReader(file) if not r.get("error")]


def draw_starts(rng, groups, count, starts=512):
    sizes = [[i for i, g in enumerate(groups) if g == h] for h in range(max(groups) + 1)]
    return [rng.choice(sizes[c % len(sizes)], count, replace=False).tolist() for c in range(starts)]


def by_rank(luck, mix):
    """Threshold of each person: the lowest numbers get 1, the highest get 3."""
    two, three = MIX[mix]
    k = [0] * len(luck)
    for rank, person in enumerate(sorted(range(len(luck)), key=lambda v: luck[v])):
        k[person] = 1 if rank < two else 2 if rank < three else 3
    return k


def reached(when, groups, home):
    others = [w >= 0 for w, g in zip(when, groups) if g != home]
    return sum(others) / len(others)


def compare_cascades(net, edges, row, name, starts, k, directed):
    shares = [reached(spread(net.n, edges, s, k[c] if isinstance(k, list) else k, directed=directed),
                      net.groups, net.groups[s[0]]) for c, s in enumerate(starts)]
    close(100 * np.mean(shares), row[f"outside_{name}"], name)
    close(100 * np.mean([x >= 0.5 for x in shares]), row[f"cascade_{name}"], name)


# ------------------------------------------------------------------------------------ EXP-6

def ways(n, edges):
    """Mean distance, one breadth-first search per person."""
    links = [[] for _ in range(n)]
    for i, j in edges:
        links[i].append(j)
        links[j].append(i)
    total = 0
    for s in range(n):
        far, line = {s: 0}, [s]
        for v in line:
            for w in links[v]:
                if w not in far:
                    far[w] = far[v] + 1
                    line.append(w)
        assert len(far) == n
        total += sum(far.values())
    return total / n / (n - 1)


def steered(rows):
    seed, share = int(rows[0]["set"]), float(rows[0]["share"])
    base, profiles = grouped(seed, share), []
    goals = {0.1: ((200, 350), (3.18, 3.32)), 0.2: ((140, 260), (2.94, 3.01))}[share]
    for row in rows:
        t, d = int(row["many_triangles"]), int(row["long_distance"])
        net = steer(base, f"{seed}/{t}{d}", goals[0][t], goals[1][d])
        links = [set() for _ in range(net.n)]
        for i, j in net.edges:
            links[i].add(j)
            links[j].add(i)
        inner = sum(net.groups[i] == net.groups[j] == net.groups[w] for i, j in net.edges
                    for w in links[i] & links[j]) // 3
        assert inner == int(row["triangles_inside"]) and abs(inner - goals[0][t]) <= 10
        mean = ways(net.n, net.edges)
        close(mean, row["mean_distance"], "distance")
        assert abs(mean - goals[1][d]) <= 0.01
        profiles.append([[sum(net.groups[w] == g for w in f) for g in range(4)] for f in links])
        rng = np.random.default_rng([seed, 6])
        for name, count in (("k2s3", 3), ("k2s5", 5)):
            starts = draw_starts(rng if name == "k2s3" else np.random.default_rng([seed, 6]),
                                 net.groups, count)
            compare_cascades(net, net.edges, row, name, starts, 2, False)
    assert all(p == profiles[0] for p in profiles) and len(profiles) == 4
    return 1


# ------------------------------------------------------------------------------------ EXP-7

def checkers(seed):
    out = []
    for share in (0.1, 0.2, 0.5):
        for net in (grouped(seed, share), grouped(seed, share, start="random"), uneven(seed, share, 0.8)):
            home, n = seed % 4, net.n
            rng = np.random.default_rng([seed, 7])
            first = rng.choice([i for i in range(n) if net.groups[i] == home], 5, replace=False).tolist()
            luck, easy = rng.random(n), rng.random(n)
            ties = np.bincount(np.array(net.edges).ravel(), minlength=n)
            orders = (sorted(range(n), key=lambda v: luck[v]),
                      sorted(range(n), key=lambda v: (-ties[v], luck[v])))
            for mix in MIX:
                k = by_rank(easy, mix)
                for order in orders:
                    for origins in (1, 5):
                        said = {s: i % origins for i, s in enumerate(first)}
                        for tenth in range(11):
                            when = spread(n, net.edges, first, k, said, set(order[:20 * tenth]), 2)
                            out.append(100 * reached(when, net.groups, home))
    return out


# ------------------------------------------------------------------------------------ EXP-8

def stopping(rows):
    seed, share = int(rows[0]["set"]), float(rows[0]["share"])
    net = grouped(seed, share)
    n, arcs = net.n, list(net.edges) + [(j, i) for i, j in net.edges]
    rng = np.random.default_rng([seed, 8])
    first = rng.choice([i for i in range(n) if net.groups[i] == seed % 4], 10, replace=False).tolist()
    leaving, held = rng.permutation(n).tolist(), rng.permutation(n).tolist()
    for row in rows:
        on, off = int(row["on"]), int(row["off"])
        ons, offs = [on] * n, [off] * n
        source = first[:5 if on == 2 else 10]
        end = lambda run: 100 * settled(*run, range(n))
        lit = reversible(n, arcs, source, ons, offs, source)
        close(100 * len(set().union(*lit[0])) / n, row["ever"], "ever")
        close(end(lit), row["lit"], "lit")
        close(end(reversible(n, arcs, lit[0][-1] - set(source), ons, offs)), row["source stops"], "source")
        for name in row:
            kind, _, value = name.rpartition(" ")
            if kind == "once":
                close(end(reversible(n, arcs, leaving[2 * int(value):], ons, offs)), row[name], name)
            elif kind == "for good":
                gone = set(leaving[:2 * int(value)])
                left = [(i, j) for i, j in arcs if i not in gone and j not in gone]
                close(end(reversible(n, left, leaving[2 * int(value):], ons, offs)), row[name], name)
        levels = [int(name[3:]) for name in row if name.startswith("up ")]
        state = frozenset()
        for name, path in (("up", levels), ("down", levels[::-1])):
            for level in path:
                run = reversible(n, arcs, state, ons, offs, held[:level])
                state = run[0][-1]
                close(end(run), row[f"{name} {level}"], f"{name} {level}")
    return 1


# ------------------------------------------------------------------------------------ EXP-9

def rebuild(row):
    seed, directed = int(row["graph"]), row["regime"] == "directed"
    draw = random.Random(f"gate2/{seed}")
    options = {"share": draw.uniform(0.02, 0.7), "spread": draw.uniform(0, 1),
               "closure": draw.uniform(0, 0.5)}
    if directed:
        options |= {"directed": True, "mutual": draw.uniform(0, 0.5)}
        if row["family"] == "silent":
            options["silent"] = 30
    if row["family"] == "unequal":
        options["sizes"] = (20, 40, 60, 80)
    net = uneven(seed, **options)
    ties = net.arcs if directed else net.edges
    assert len(set(ties)) == len(ties) == (1600 if directed else 800)
    cross = np.mean([net.groups[i] != net.groups[j] for i, j in ties])
    assert abs(cross - options["share"]) <= 0.001 and isclose(cross, float(row["cross_share"]))
    return net, ties, directed


def algebra(row):
    net, ties, directed = rebuild(row)
    m = np.eye(net.n, dtype=np.int64)
    for i, j in ties:
        m[j, i] -= 1
        if not directed:
            m[i, j] -= 1
    heard = {i for i, _ in ties} | (set() if directed else {j for _, j in ties})
    sinks = net.n - len(heard)
    assert sinks == (30 if row["family"] == "silent" else 0)
    # A sink gives a zero column instead of no column: same image, so the same cokernel.
    for i in set(range(net.n)) - heard:
        m[:, i] = 0
    found = [modulo(m, p) for p in BIG]
    free = net.n - max(rank for rank, _ in found)
    assert free == int(row["k0_free_rank"]), "free rank"
    if directed:
        assert free - sinks == int(row["k1_rank"]), "rank of K_1"
    for p in (2, 3, 7):
        assert net.n - modulo(m, p)[0] - free == int(row[f"k0_rank_{p}"]), "torsion"
    if not free:
        _, log = np.linalg.slogdet(m.astype(float))
        close(log, row["k0_log_order"], "order")
        close(log, row["log_volume" if directed else "log_pdet"], "THM-23")
    if not sinks:                             # THM-22 against the pushes that were tried
        part = 0.5 ** (free + int(row["k0_rank_2"]))
        assert abs(float(row["parity"]) / 100 - part) <= 6 * sqrt(part * (1 - part) / 512), "parity"
    return 1


def spreading(row):
    net, ties, directed = rebuild(row)
    rng = np.random.default_rng([int(row["graph"]), 9])
    for name, k, count in (("k2s3", 2, 3), ("k2s5", 2, 5), ("k3s10", 3, 10), ("mixed", None, 5)):
        starts = draw_starts(rng, net.groups, count)
        if k is None:
            luck = rng.random((net.n, 512))
            k = [by_rank(luck[:, c], "strong") for c in range(512)]
        compare_cascades(net, ties, row, name, starts, k, directed)
    return 1


def bundles(rows, *columns):
    out = {}
    for r in rows:
        out.setdefault(tuple(r[c] for c in columns), []).append(r)
    return list(out.values())


def some(items, limit):
    return items[::max(1, len(items) // limit)][:limit] if limit else items


def main():
    what, folder = sys.argv[1], Path(sys.argv[2])
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
    with Pool(4) as pool:
        if what == "checkers":
            report, saved = json.loads((folder / "analysis.json").read_text()), read(folder / "curves.csv")
            data = np.array(pool.map(checkers, range(report["seed"], report["seed"] + report["sets"]),
                                     chunksize=2))
            found = zip((100 * (data >= 50)).mean(axis=0), data.mean(axis=0))
            for row, (cascades, mean) in zip(saved, found, strict=True):
                close(cascades, row["cascades"], row)
                close(mean, row["outside"], row)
            print(f"{data.size} runs agree with {folder}")
            return
        if what == "steered":
            job, items = steered, bundles(read(folder / "networks.csv.gz"), "set", "share")
        elif what == "reversible":
            job, items = stopping, bundles(read(folder / "runs.csv.gz"), "set", "share")
        else:
            job = {"algebra": algebra, "spread": spreading}[what]
            items = some(read(folder / "directed.csv.gz"), limit) + some(read(folder / "uneven.csv.gz"), limit)
            limit = None
        done = sum(pool.imap_unordered(job, some(items, limit)))
        print(f"{what}: {done} agree with {folder}")


if __name__ == "__main__":
    main()
