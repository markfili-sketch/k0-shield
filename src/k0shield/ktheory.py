"""K-theory of the graph C*-algebra of an undirected graph, over the integers.

Each undirected tie becomes two opposite arrows. Without isolated nodes the
directed graph has no sinks, and with B = I - A (A is symmetric, so A^T = A)

    K_0 = coker(B: Z^n -> Z^n),   K_1 = ker(B).

The Smith normal form of B gives both groups exactly. See docs/ktheory.md.
"""

from dataclasses import dataclass
from math import log

import flint


@dataclass(frozen=True)
class K0:
    free_rank: int
    torsion: tuple  # invariant factors above 1, each dividing the next

    @property
    def log_order(self):
        """Natural logarithm of the order of the torsion subgroup."""
        return sum(log(d) for d in self.torsion)

    @property
    def log_exponent(self):
        return log(self.torsion[-1]) if self.torsion else 0.0

    def rank_at(self, p):
        """Number of cyclic torsion factors whose order is divisible by p."""
        return sum(d % p == 0 for d in self.torsion)


def bowen_franks_matrix(adjacency):
    n = len(adjacency)
    if any(not any(row) for row in adjacency):
        raise ValueError("an isolated node is a sink: the formula does not apply")
    return [[int(i == j) - int(adjacency[i][j]) for j in range(n)] for i in range(n)]


def smith_diagonal(matrix):
    n = len(matrix)
    form = flint.fmpz_mat(matrix).snf()
    return [abs(int(form[i, i])) for i in range(n)]


def k0(adjacency):
    diagonal = smith_diagonal(bowen_franks_matrix(adjacency))
    return K0(diagonal.count(0), tuple(d for d in diagonal if d > 1))
