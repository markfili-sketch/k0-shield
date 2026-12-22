import math
from collections import Counter
from itertools import combinations

import networkx as nx
import numpy as np
import pytest

from k0shield.ktheory import bowen_franks_matrix, k0, smith_diagonal
from k0shield.measures import adjacency, classic
from k0shield.networks import grouped
from replication.algebra import modulo, smith

ATLAS = [g for g in nx.graph_atlas_g() if g.number_of_nodes() > 1 and nx.is_connected(g)]


def table(graph):
    return nx.to_numpy_array(graph, dtype=int).tolist()


def test_four_node_table():
    """The six classes of connected graphs on four labelled nodes."""
    pairs, found = list(combinations(range(4), 2)), Counter()
    for mask in range(64):
        graph = nx.empty_graph(4)
        graph.add_edges_from(e for i, e in enumerate(pairs) if mask >> i & 1)
        if nx.is_connected(graph):
            degrees = tuple(sorted(d for _, d in graph.degree))
            found[degrees, k0(table(graph)).torsion] += 1
    assert found == {((1, 1, 1, 3), (2,)): 4, ((1, 1, 2, 2), ()): 12, ((1, 2, 2, 3), (4,)): 12,
                     ((2, 2, 2, 2), (3,)): 3, ((2, 2, 3, 3), (8,)): 6,
                     ((3, 3, 3, 3), (2, 2, 4)): 1}


def test_smith_agrees_with_a_second_program():
    for graph in ATLAS[::3]:
        m = bowen_franks_matrix(table(graph))
        assert smith_diagonal(m) == smith(m)


def kernel_basis(m):
    """Basis of the integer kernel: the rows of U that U M sends to zero, U unimodular."""
    n = len(m)
    rows = [list(r) + [int(i == j) for j in range(n)] for i, r in enumerate(m)]
    top = 0
    for c in range(n):
        while True:
            live = [r for r in range(top, n) if rows[r][c]]
            if not live:
                break
            best = min(live, key=lambda r: abs(rows[r][c]))
            rows[top], rows[best] = rows[best], rows[top]
            for r in range(top + 1, n):
                q = rows[r][c] // rows[top][c]
                rows[r] = [a - q * b for a, b in zip(rows[r], rows[top])]
            if not any(rows[r][c] for r in range(top + 1, n)):
                top += 1
                break
    return np.array([r[n:] for r in rows[top:]], dtype=float).reshape(n - top, n)


def test_order_of_the_torsion_on_every_small_graph():
    """THM-1 and THM-2 on all connected graphs with 2 to 7 nodes."""
    singular = 0
    for graph in ATLAS:
        a = table(graph)
        group, m = k0(a), np.array(bowen_franks_matrix(a))
        values = np.linalg.eigvalsh(m.astype(float))
        product = np.abs(values[np.abs(values) > 1e-8]).prod()
        basis = kernel_basis(m.tolist())
        assert len(basis) == group.free_rank
        volume = round(np.linalg.det(basis @ basis.T)) if len(basis) else 1
        assert math.isclose(product, math.prod(group.torsion) * volume, rel_tol=1e-6)
        singular += group.free_rank > 0
    assert len(ATLAS) == 995 and singular > 50


def test_equal_spectrum_does_not_fix_the_group():
    """The shape of K_0 is not a function of the eigenvalues, so EXP-1 has a question."""
    seen = {}
    for graph in ATLAS:
        key = tuple(np.poly(nx.to_numpy_array(graph)).round().astype(int))
        seen.setdefault(key, set()).add((k0(table(graph)).free_rank, k0(table(graph)).torsion))
    assert any(len(groups) > 1 for groups in seen.values())


@pytest.mark.parametrize("share", [0.05, 0.3])
def test_networks_of_the_experiment(share):
    net = grouped(21, share)
    a = adjacency(net.n, net.edges)
    group = k0(a.tolist())
    assert group.torsion[-1] % 7 == 0                             # LEM-3
    assert math.isclose(group.log_order, classic(a, net.groups)["log_pdet"], rel_tol=1e-9)
    m = np.array(bowen_franks_matrix(a.tolist()))
    for p in (2, 3, 7):
        assert net.n - modulo(m, p)[0] == group.rank_at(p)
    big = 2147483629
    assert modulo(m, big)[1] in {math.prod(group.torsion) % big, -math.prod(group.torsion) % big}


def test_group_does_not_depend_on_names():
    net = grouped(5, 0.2)
    a = adjacency(net.n, net.edges)
    order = np.random.default_rng(0).permutation(net.n)
    assert k0(a.tolist()) == k0(a[np.ix_(order, order)].tolist())


def test_isolated_nodes_are_refused():
    with pytest.raises(ValueError):
        k0([[0, 0], [0, 0]])


def test_classic_measures_against_networkx():
    net = grouped(8, 0.25, inner=0.5, degrees=(6, 10, 6, 10))
    graph = nx.Graph(net.edges)
    m = classic(adjacency(net.n, net.edges), net.groups)
    assert math.isclose(m["transitivity"], nx.transitivity(graph))
    assert math.isclose(m["mean_distance"], nx.average_shortest_path_length(graph))
    assert m["diameter"] == nx.diameter(graph)
    squares = sum(1 for _ in nx.simple_cycles(graph, length_bound=4) if len(_) == 4)
    assert m["squares"] == squares
    inner = nx.Graph([e for e in net.edges if net.groups[e[0]] == net.groups[e[1]]])
    assert m["triangles_inside"] == sum(nx.triangles(inner).values()) // 3
