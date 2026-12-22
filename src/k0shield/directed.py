"""Measures and K-theory of directed networks. Row j of a matrix marks the people whom j hears.

So the matrix is the transpose of the adjacency matrix of the graph with an arrow from i to
j when j hears i. For a graph with finitely many arrows (docs/ktheory.md)

    K_0 = coker(I - A^T restricted to the people heard by somebody),   K_1 = its kernel.
"""

import flint
import numpy as np
from scipy.sparse.csgraph import connected_components

from .ktheory import K0

D1 = ("cross_share", "in_sd", "out_sd")
D2 = D1 + (
    "in_out", "mutual", "sinks", "alone", "one_heard", "strong", "chains", "loops",
    "chains_inside", "shared_pairs", "wide_people", "wide_pairs", "reach", "closeness", "diameter",
    "radius", "second", "energy", "near_one", "sigma_1", "log_volume",
)
K_MEASURES = ("k0_free_rank", "k1_rank", "k0_factors", "k0_log_order", "k0_log_exponent",
              "k0_rank_2", "k0_rank_3", "k0_rank_7")
D3 = D2 + K_MEASURES


def relation(hears):
    """I - A^T without the columns of the sinks, the people whom nobody hears."""
    hears = np.asarray(hears)
    n = len(hears)
    return (np.eye(n, dtype=np.int64) - hears)[:, hears.sum(axis=0) > 0]


def groups_of(hears):
    """K_0 as a K0 record, and the rank of K_1."""
    matrix = relation(hears)
    form = flint.fmpz_mat(matrix.tolist()).snf()
    diagonal = [abs(int(form[i, i])) for i in range(matrix.shape[1])]
    rank = sum(d > 0 for d in diagonal)
    k0 = K0(len(matrix) - rank, tuple(d for d in diagonal if d > 1))
    return k0, matrix.shape[1] - rank


def algebraic(hears):
    k0, k1 = groups_of(hears)
    return dict(zip(K_MEASURES, (
        k0.free_rank, k1, len(k0.torsion), k0.log_order, k0.log_exponent,
        k0.rank_at(2), k0.rank_at(3), k0.rank_at(7))))


def log_volume(hears):
    """Log of the product of the nonzero singular values of the relation matrix.

    Equal to the log of the order of K_0 when nobody is a sink and det(I - A) is not zero.
    """
    values = np.linalg.svd(relation(hears).astype(float), compute_uv=False)
    return float(np.log(values[values > 1e-8]).sum())


def steps(hears):
    """steps[j, i]: length of the shortest way from i to j, -1 if there is none."""
    links = np.asarray(hears, dtype=np.float32)
    n = len(links)
    out = np.where(np.eye(n, dtype=bool), 0, -1)
    layer, step = np.eye(n, dtype=bool), 0
    while layer.any():
        step += 1
        layer = (links @ layer.astype(np.float32) > 0) & (out < 0)
        out[layer] = step
    return out


def classic(hears, groups):
    a, groups = np.asarray(hears, dtype=np.int64), np.asarray(groups)
    n, total = len(a), int(a.sum())
    same = groups[:, None] == groups[None, :]
    into, out = a.sum(axis=1), a.sum(axis=0)
    common, off = a @ a.T, ~np.eye(n, dtype=bool)
    far = steps(a)
    member = np.eye(groups.max() + 1, dtype=np.int64)[groups]
    foreign = (a @ member) * (1 - member)
    inside = a * same
    values = np.linalg.eigvals(a.astype(float))
    size = np.sort(np.abs(values))
    flat = into.std() * out.std()
    return {
        "cross_share": float((a * ~same).sum() / total),
        "in_sd": float(into.std()),
        "out_sd": float(out.std()),
        "in_out": float(((into - into.mean()) * (out - out.mean())).mean() / flat) if flat else 0.0,
        "mutual": float((a * a.T).sum() / total),
        "sinks": int((out == 0).sum()),                  # heard by nobody
        "alone": int((into == 0).sum()),                 # hear nobody
        "one_heard": int((into == 1).sum()),             # never reach a threshold of 2
        "strong": float(np.bincount(connected_components(a, connection="strong")[1]).max() / n),
        "chains": int(((a @ a) * a).sum()),              # j hears i, and somebody who hears i
        "loops": int(np.einsum("ij,jk,ki->", a, a, a)) // 3,
        "chains_inside": int(((inside @ inside) * inside).sum()),
        "shared_pairs": int((common * (common - 1) // 2)[off].sum()) // 2,
        "wide_people": float((foreign >= 2).any(axis=1).mean()),
        "wide_pairs": float((foreign >= 2).sum() / n),
        "reach": float((far >= 0).mean()),
        "closeness": float((1 / far[(far > 0)]).sum() / (n * (n - 1))),
        "diameter": int(far.max()),
        "radius": float(size[-1]),
        "second": float(size[-2]),
        "energy": float(size.mean()),
        "near_one": int((np.abs(1 - values) < 0.1).sum()),
        "sigma_1": float(np.linalg.norm(a.astype(float), 2)),
        "log_volume": log_volume(a),
    }
