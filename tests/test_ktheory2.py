"""K-theory of directed networks: groups, size, and the one rule in which it must count."""

import math
import random
from itertools import product

import numpy as np
import pytest

from k0shield.directed import classic, groups_of, log_volume, relation
from k0shield.ktheory import k0
from k0shield.topologies import hears, uneven
from replication.algebra import modulo, smith
from tests.test_ktheory import kernel_basis


def random_hears(seed, n=None, sinks=False):
    rng = np.random.default_rng(seed)
    n = n or int(rng.integers(2, 9))
    a = (rng.random((n, n)) < rng.uniform(0.15, 0.6)).astype(int)
    np.fill_diagonal(a, 0)
    if not sinks:
        for i in np.flatnonzero(a.sum(axis=0) == 0):
            a[(i + 1) % n, i] = 1
    return a


def test_known_groups():
    ring = np.roll(np.eye(4, dtype=int), 1, axis=0)             # one directed cycle: C(T) x M_4
    group, k1 = groups_of(ring)
    assert (group.free_rank, group.torsion, k1) == (1, (), 1)
    line = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]])         # 0 -> 1 -> 2, a sink: M_3
    group, k1 = groups_of(line)
    assert (group.free_rank, group.torsion, k1) == (1, (), 0)
    fork = np.array([[0, 0, 0], [1, 0, 0], [1, 0, 0]])         # two sinks: two matrix blocks
    group, k1 = groups_of(fork)
    assert (group.free_rank, group.torsion, k1) == (2, (), 0)
    full = 1 - np.eye(4, dtype=int)
    assert groups_of(full) == (k0(full.tolist()), 0)


@pytest.mark.parametrize("seed", range(200))
def test_groups_against_the_second_program(seed):
    a = random_hears(seed, sinks=seed % 2 == 1)
    m = relation(a)
    if not m.shape[1]:
        return
    group, k1 = groups_of(a)
    diagonal = smith(m.tolist())
    assert group.torsion == tuple(d for d in diagonal if d > 1)
    assert group.free_rank - k1 == (a.sum(axis=0) == 0).sum()                         # sinks
    # THM-23: volume = size of the torsion times the volumes of the two integer kernels.
    volumes = 1.0
    for side in (m.T, m):
        square = np.zeros((max(side.shape),) * 2, dtype=int)
        square[:side.shape[0], :side.shape[1]] = side
        basis = kernel_basis(square.tolist())[:, :side.shape[0]]
        basis = basis[np.any(basis != 0, axis=1)]
        if len(basis):
            volumes *= math.sqrt(round(np.linalg.det(basis @ basis.T)))
    assert math.isclose(math.exp(log_volume(a)), math.prod(group.torsion) * volumes, rel_tol=1e-6)


@pytest.mark.parametrize("seed", range(60))
def test_parity_rule_counts_its_final_states(seed):
    """THM-22, by listing all states of small networks without sinks."""
    a = random_hears(seed, n=2 + seed % 6)
    n = len(a)
    group, _ = groups_of(a)
    rng = random.Random(seed)
    size = group.free_rank + group.rank_at(2)
    push = [rng.randrange(2) for _ in range(n)]
    for outside, allowed in (([0] * n, {2 ** size}), (push, {0, 2 ** size})):
        still = sum(all((a[i] @ x + outside[i]) % 2 == x[i] for i in range(n))
                    for x in product((0, 1), repeat=n))
        assert still in allowed


@pytest.mark.parametrize("silent", [0, 25])
def test_networks_of_the_experiment(silent):
    net = uneven(9, 0.2, 0.6, closure=0.2, directed=True, mutual=0.2, silent=silent)
    a = hears(net)
    group, k1 = groups_of(a)
    assert group.free_rank - k1 == silent == classic(a, net.groups)["sinks"]
    if not silent and not group.free_rank:                                             # THM-20
        assert math.isclose(group.log_order, log_volume(a), rel_tol=1e-9)
        m = np.eye(net.n, dtype=int) - a
        for p in (2, 3, 7):
            assert net.n - modulo(m, p)[0] == group.rank_at(p)
