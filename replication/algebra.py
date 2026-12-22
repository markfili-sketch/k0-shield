"""Second computation of K_0, without FLINT and without src/k0shield."""

import numpy as np


def smith(matrix):
    """Diagonal of the Smith form by integer row and column operations. Small matrices only."""
    m, out = [list(map(int, r)) for r in matrix], []
    while m and m[0]:
        cells = [(abs(v), i, j) for i, r in enumerate(m) for j, v in enumerate(r) if v]
        if not cells:
            return out + [0] * min(len(m), len(m[0]))
        _, i, j = min(cells)
        m[0], m[i] = m[i], m[0]
        for r in m:
            r[0], r[j] = r[j], r[0]
        p = m[0][0]
        for r in m[1:]:
            q = r[0] // p
            for c in range(len(r)):
                r[c] -= q * m[0][c]
        for c in range(1, len(m[0])):
            q = m[0][c] // p
            for r in m:
                r[c] -= q * r[0]
        if any(r[0] for r in m[1:]) or any(m[0][1:]):
            continue
        bad = next((r for r in m[1:] if any(v % p for v in r)), None)
        if bad:                               # p must divide everything that is left
            m[0] = [a + b for a, b in zip(m[0], bad)]
            continue
        out.append(abs(p))
        m = [r[1:] for r in m[1:]]
    return out


def modulo(matrix, p):
    """Rank and determinant modulo a prime below 2^31, by Gaussian elimination."""
    m = np.array(matrix, dtype=np.int64) % p
    n, rank, det = len(m), 0, 1
    for c in range(n):
        rows = np.flatnonzero(m[rank:, c])
        if not len(rows):
            det = 0
            continue
        r = rank + rows[0]
        if r != rank:
            m[[rank, r]] = m[[r, rank]]
            det = -det
        pivot = int(m[rank, c])
        det = det * pivot % p
        row = m[rank, c:] * pow(pivot, -1, p) % p
        below = rank + 1 + np.flatnonzero(m[rank + 1:, c])
        m[below, c:] = (m[below, c:] - m[below, c][:, None] * row) % p
        rank += 1
    return rank, det % p if rank == n else 0
