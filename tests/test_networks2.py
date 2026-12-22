"""Uneven and directed networks, steering, thresholds that differ, reversible sharing."""

import random
from itertools import combinations, product

import networkx as nx
import numpy as np
import pytest

from k0shield.directed import classic
from k0shield.networks import Network, grouped
from k0shield.reversible import loop
from k0shield.reversible import run as run_reversible
from k0shield.threshold import neighbours, run, run_batch
from k0shield.topologies import Directed, hears, steer, total_distance, uneven, _slots
from replication.reversible import reversible, settled
from replication.spread import spread

ARCS = list(product(range(3), repeat=2))
ARCS = [(i, j) for i, j in ARCS if i != j]


def random_directed(rng, n=None):
    n = n or rng.randint(3, 18)
    density = rng.uniform(0.1, 0.5)
    return n, [(i, j) for i in range(n) for j in range(n) if i != j and rng.random() < density]


def matrix(n, arcs):
    a = np.zeros((n, n), int)
    for i, j in arcs:
        a[j, i] = 1
    return a


# ------------------------------------------------------------------ thresholds that differ

@pytest.mark.parametrize("seed", range(150))
def test_own_thresholds_in_three_implementations(seed):
    rng = random.Random(f"own/{seed}")
    n, arcs = random_directed(rng)
    k, need = [rng.randint(1, 3) for _ in range(n)], [rng.randint(1, 3) for _ in range(n)]
    starters = rng.sample(range(n), rng.randint(1, 3))
    origins = {s: rng.randrange(3) for s in starters}
    checkers = {i for i in range(n) if rng.random() < 0.5}
    slow = spread(n, arcs, starters, k, origins, checkers, need, directed=True)
    listeners = [set() for _ in range(n)]
    for i, j in arcs:
        listeners[i].add(j)
    assert run(listeners, starters, k, origins, checkers, need) == slow
    active, masks, check = np.zeros((n, 1), bool), np.zeros((n, 1), int), np.zeros((n, 1), bool)
    active[starters], check[list(checkers)] = True, True
    for s in starters:
        masks[s] = 1 << origins[s]
    for own, wish in ((k, need), (np.array(k)[:, None], np.array(need)[:, None])):
        found = run_batch(matrix(n, arcs), active, own, masks, check, wish)
        assert found[:, 0].tolist() == slow


def test_all_graphs_with_four_nodes_and_two_kinds_of_people():
    pairs = list(combinations(range(4), 2))
    for mask in range(64):
        edges = [e for i, e in enumerate(pairs) if mask >> i & 1]
        for k in product((1, 2), repeat=4):
            for starters in combinations(range(4), 2):
                assert (run(neighbours(4, edges), starters, list(k))
                        == spread(4, edges, starters, list(k)))


@pytest.mark.parametrize("seed", range(100))
def test_theorems_with_own_thresholds(seed):
    rng = random.Random(f"theorems/{seed}")
    n, arcs = random_directed(rng)
    listeners = [set() for _ in range(n)]
    for i, j in arcs:
        listeners[i].add(j)
    k = [rng.randint(2, 4) for _ in range(n)]
    starters = rng.sample(range(n), rng.randint(2, 3))
    everybody = range(n)
    # THM-20 b: all origins distinct and nobody needs more origins than the smallest threshold.
    assert run(listeners, starters, k, None, everybody, need=min(k)) == run(listeners, starters, k)
    # THM-20 a: fewer origins than needed.
    when = run(listeners, starters, k, dict.fromkeys(starters, "one"), everybody, need=2)
    assert all(w == -1 for i, w in enumerate(when) if i not in starters)


def test_checkers_can_lose_a_true_message():
    """Counterexample after THM-20: two easy people repeat one starter to a checker."""
    graph = neighbours(5, [(0, 1), (0, 2), (1, 3), (2, 3)])
    k = [1, 1, 1, 2, 2]
    assert run(graph, [0, 4], k)[3] == 2
    assert run(graph, [0, 4], k, None, checkers=[3], need=2)[3] == -1


@pytest.mark.parametrize("k", [[1, 1], [1, 1, 0], [1, 1, 1.5], [1, 1, True]])
def test_wrong_thresholds_are_refused(k):
    with pytest.raises(ValueError):
        run(neighbours(3, [(0, 1)]), [0], k)


def test_wrong_batch_thresholds_are_refused():
    a, active = np.zeros((3, 3)), np.ones((3, 2), bool)
    for k in (0, 1.5, np.ones(2, int), np.ones((2, 3), int)):
        with pytest.raises(ValueError):
            run_batch(a, active, k)


# ------------------------------------------------------------------ generators

@pytest.mark.parametrize("options", [
    {}, {"spread": 0.0}, {"spread": 1.0}, {"closure": 0.6}, {"sizes": (20, 40, 60, 80)},
    {"directed": True}, {"directed": True, "spread": 1.0, "mutual": 0.5, "closure": 0.3},
    {"directed": True, "silent": 30}])
def test_uneven_networks_have_the_declared_properties(options):
    options = {"share": 0.2, "spread": 0.5} | options
    net = uneven(3, **options)
    assert net == uneven(3, **options) != uneven(4, **options)
    a, directed = hears(net), options.get("directed", False)
    assert a.sum() == 1600 and not a.diagonal().any()
    assert isinstance(net, Directed) == directed and (a == a.T).all() == (not directed)
    groups = np.array(net.groups)
    assert (a * (groups[:, None] != groups)).sum() == 320
    assert a.sum(axis=1).min() >= 2
    assert (a.sum(axis=0) == 0).sum() == options.get("silent", 0)


def test_the_settings_do_what_they_say():
    mean = lambda **o: {k: np.mean([classic(hears(n := uneven(s, 0.2, **o)), n.groups)[k]
                                    for s in range(5)])
                        for k in ("in_sd", "out_sd", "mutual", "chains")}
    flat, wild = mean(spread=0.0), mean(spread=1.0)
    assert wild["in_sd"] > flat["in_sd"] + 2
    base = mean(spread=0.3, directed=True)
    assert mean(spread=1.0, directed=True)["out_sd"] > base["out_sd"] + 2
    assert mean(spread=0.3, directed=True, mutual=0.5)["mutual"] > base["mutual"] + 0.2
    assert mean(spread=0.3, directed=True, closure=0.5)["chains"] > base["chains"] * 1.3


def test_total_distance():
    for seed in range(20):
        graph = nx.gnp_random_graph(70, 0.06, seed=seed)
        slots = _slots([set(graph[i]) or {i} for i in graph])
        found = total_distance(slots)
        if nx.is_connected(graph):
            assert found == round(nx.average_shortest_path_length(graph) * 70 * 69)
        else:
            assert found is None


@pytest.mark.parametrize("triangles, distance", [(140, 2.94), (260, 3.01)])
def test_steering_changes_only_the_arrangement(triangles, distance):
    before = grouped(8, 0.2)
    after = steer(before, 8, triangles, distance)
    assert after == steer(before, 8, triangles, distance)
    ties = lambda net: hears(net) @ np.eye(4, dtype=int)[list(net.groups)]
    assert (ties(before) == ties(after)).all()              # contacts of each person in each group
    graph = nx.Graph(after.edges)
    assert len(set(after.edges)) == 800 and nx.is_connected(graph)
    assert abs(nx.average_shortest_path_length(graph) - distance) <= 0.01
    inner = nx.Graph([e for e in after.edges if after.groups[e[0]] == after.groups[e[1]]])
    assert abs(sum(nx.triangles(inner).values()) // 3 - triangles) <= 10


def test_directed_measures_against_networkx():
    net = uneven(2, 0.2, 0.7, closure=0.2, directed=True, mutual=0.2, silent=10)
    graph = nx.DiGraph(net.arcs)
    graph.add_nodes_from(range(net.n))
    m = classic(hears(net), net.groups)
    assert m["sinks"] == 10 == sum(d == 0 for _, d in graph.out_degree)
    assert m["strong"] * net.n == max(map(len, nx.strongly_connected_components(graph)))
    assert np.isclose(m["mutual"], nx.reciprocity(graph))
    ways = [d for _, row in nx.all_pairs_shortest_path_length(graph) for d in row.values()]
    assert np.isclose(m["reach"], len(ways) / net.n ** 2) and m["diameter"] == max(ways)
    assert m["loops"] == sum(1 for c in nx.simple_cycles(graph, length_bound=3) if len(c) == 3)
    chains = sum(graph.has_edge(i, j) for m_ in graph for i in graph.pred[m_] for j in graph.succ[m_]
                 if i != j)
    assert m["chains"] == chains


# ------------------------------------------------------------------ reversible sharing

@pytest.mark.parametrize("seed", range(150))
def test_reversible_in_two_implementations(seed):
    rng = random.Random(f"reversible/{seed}")
    n, arcs = random_directed(rng)
    if seed % 2:
        arcs = sorted(set(arcs) | {(j, i) for i, j in arcs})
    on = [rng.randint(1, 3) for _ in range(n)]
    off = [rng.randint(0, k) for k in on]
    start, pinned = rng.sample(range(n), 2), rng.sample(range(n), rng.randint(0, 2))
    states, period = reversible(n, arcs, start, on, off, pinned)
    column = lambda people: np.isin(np.arange(n), people)[:, None]
    fast = run_reversible(matrix(n, arcs), column(start), on, off, column(pinned))
    assert fast.period[0] == period and fast.last[0] == len(states) - 1
    for state, row in zip(states, fast.states[:, :, 0]):
        assert state == set(np.flatnonzero(row).tolist())
    assert np.isclose(fast.final()[:, 0].mean(), settled(states, period, range(n)))
    if seed % 2:
        assert period in (1, 2)                                                    # THM-21


def test_off_zero_is_permanent_sharing():
    net = grouped(3, 0.2)
    a, active = hears(net), np.zeros((200, 20), bool)
    rng = np.random.default_rng(0)
    for c in range(20):
        active[rng.choice(50, 3, replace=False), c] = True
    history = run_reversible(a, active, 2, 0)
    when = run_batch(a, active, 2)
    assert (history.ever() == (when >= 0)).all() and (history.period == 1).all()
    for t in range(len(history.states)):
        assert (history.states[t] == ((when >= 0) & (when <= t))).all()


def test_a_directed_ring_can_turn_for_ever():
    ring = matrix(5, [(i, (i + 1) % 5) for i in range(5)])
    start = np.eye(5, dtype=bool)[:, :1]
    assert run_reversible(ring, start, 1, 1).period[0] == 5
    cut = run_reversible(ring, start, 1, 1, steps=3)
    assert cut.period[0] == 0 and np.isnan(cut.final()).all()


def test_loop_depends_on_history():
    """A clique with on = 3, off = 1: three pinned people light it, one keeps it alight."""
    a = 1 - np.eye(6, dtype=int)
    up, down = loop(a, np.arange(6)[:, None], [0, 1, 2, 3, 4], 3, 1)
    assert up[:, 0].tolist() == [0, 1 / 6, 2 / 6, 1, 1] and (down == 1).all()
    with pytest.raises(ValueError):
        loop(a, np.arange(6)[:, None], [0, 1], 3, 0)


def test_wrong_reversible_settings_are_refused():
    a, start = np.zeros((3, 3)), np.ones((3, 1), bool)
    for on, off in ((2, 3), (2, -1), (0, 0), (2, 0.5)):
        with pytest.raises(ValueError):
            run_reversible(a, start, on, off)


def test_networks_type_is_unchanged():
    assert isinstance(uneven(1, 0.2, 0.5), Network)
