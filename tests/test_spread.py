import random
from itertools import combinations

import numpy as np
import pytest

from k0shield.networks import connected, grouped
from k0shield.threshold import neighbours, run, run_batch
from replication.spread import spread

PAIRS = list(combinations(range(4), 2))


def matrix(n, edges):
    a = np.zeros((n, n), int)
    for i, j in edges:
        a[i, j] = a[j, i] = 1
    return a


def test_all_graphs_with_four_nodes():
    """4,096 comparisons, step by step, between two implementations."""
    done = 0
    for mask in range(64):
        edges = [e for i, e in enumerate(PAIRS) if mask >> i & 1]
        graph = neighbours(4, edges)
        for size in range(5):
            for starters in combinations(range(4), size):
                for k in range(1, 5):
                    assert run(graph, starters, k) == spread(4, edges, starters, k)
                    done += 1
    assert done == 4096


def test_square():
    square = [(0, 1), (1, 2), (2, 3), (0, 3)]
    assert run(neighbours(4, square), [0, 1], 2) == [0, 0, -1, -1]
    assert run(neighbours(4, square), [0, 2], 2) == [0, 1, 0, 1]


def random_case(seed):
    rng = random.Random(seed)
    n = rng.randint(5, 25)
    edges = [e for e in combinations(range(n), 2) if rng.random() < rng.uniform(0.1, 0.5)]
    starters = rng.sample(range(n), rng.randint(1, 5))
    k = rng.randint(1, 3)
    checkers = {i for i in range(n) if rng.random() < rng.random()}
    return rng, n, edges, starters, k, checkers


@pytest.mark.parametrize("seed", range(150))
def test_three_implementations_with_checkers(seed):
    rng, n, edges, starters, k, checkers = random_case(seed)
    origins = {s: rng.randrange(3) for s in starters}
    slow = spread(n, edges, starters, k, origins, checkers)
    assert run(neighbours(n, edges), starters, k, origins, checkers) == slow
    active = np.zeros((n, 1), bool)
    active[starters] = True
    masks, check = np.zeros((n, 1), int), np.zeros((n, 1), bool)
    for s in starters:
        masks[s] = 1 << origins[s]
    check[list(checkers)] = True
    assert run_batch(matrix(n, edges), active, k, masks, check)[:, 0].tolist() == slow


@pytest.mark.parametrize("seed", range(100))
def test_theorems_on_checkers(seed):
    rng, n, edges, starters, k, checkers = random_case(seed)
    graph = neighbours(n, edges)
    # THM-5: distinct origins, checkers change nothing.
    assert run(graph, starters, k, None, checkers) == run(graph, starters, k)
    # THM-4: fewer than k origins, no checker shares.
    if k > 1:
        when = run(graph, starters, k, dict.fromkeys(starters, "one"), checkers)
        assert all(when[c] == -1 for c in checkers - set(starters))


def test_relabelling_changes_nothing():
    net = grouped(3, 0.2)
    names = list(range(net.n))
    random.Random(0).shuffle(names)
    moved = [tuple(sorted((names[i], names[j]))) for i, j in net.edges]
    a = run(neighbours(net.n, net.edges), [0, 5, 9], 2)
    b = run(neighbours(net.n, moved), [names[i] for i in (0, 5, 9)], 2)
    assert a == [b[names[i]] for i in range(net.n)]


def test_disconnected_parts_stay_apart():
    assert run(neighbours(4, [(0, 1), (2, 3)]), [0], 1) == [0, 1, -1, -1]


@pytest.mark.parametrize("edges", [[(0, 0)], [(1, 0)], [(0, 1), (0, 1)], [(0, 9)]])
def test_wrong_edges_are_refused(edges):
    with pytest.raises(ValueError):
        neighbours(3, edges)


@pytest.mark.parametrize("starters, k", [([0, 0], 1), ([5], 1), ([0], 0), ([0], 1.5)])
def test_wrong_starts_are_refused(starters, k):
    with pytest.raises(ValueError):
        run(neighbours(3, [(0, 1)]), starters, k)


@pytest.mark.parametrize("options", [
    {"share": 0.05}, {"share": 0.7}, {"share": 0.2, "inner": 0.8},
    {"share": 0.3, "start": "random"}, {"share": 0.2, "sizes": (20, 40, 60, 80)},
    {"share": 0.2, "degrees": (6, 10, 6, 10)}])
def test_networks_have_the_declared_properties(options):
    net = grouped(11, **options)
    assert net == grouped(11, **options) != grouped(12, **options)
    degree = matrix(net.n, net.edges).sum(axis=0)
    wanted = options.get("degrees", (8,) * 4)
    assert all(degree[i] == wanted[g] for i, g in enumerate(net.groups))
    cross = np.mean([net.groups[i] != net.groups[j] for i, j in net.edges])
    assert abs(cross - options["share"]) < 0.003 and connected(net.n, net.edges)


def test_inner_swaps_leave_cross_ties_alone():
    outer = lambda net: {e for e in net.edges if net.groups[e[0]] != net.groups[e[1]]}
    before, after = grouped(4, 0.2), grouped(4, 0.2, inner=0.8)
    assert outer(before) == outer(after)
    inside = set(before.edges) - outer(before)
    assert 0.8 <= len(inside - set(after.edges)) / len(inside) < 0.82
