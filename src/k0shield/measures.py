"""Graph measures used as predictors. Names starting with k0_ come from K-theory only."""

import numpy as np

from .ktheory import k0

B1 = ("cross_share", "degree_sd")
B2 = B1 + (
    "transitivity", "triangles_inside", "squares", "mean_distance", "diameter",
    "wide_nodes", "wide_pairs", "lambda_2", "lambda_min", "abs_gap", "energy",
    "near_one", "log_pdet",
)
K0_MEASURES = ("k0_free_rank", "k0_factors", "k0_log_order", "k0_log_exponent",
               "k0_rank_2", "k0_rank_3", "k0_rank_7")
B3 = B2 + K0_MEASURES


def adjacency(n, edges):
    a = np.zeros((n, n), dtype=np.int64)
    for i, j in edges:
        a[i, j] = a[j, i] = 1
    return a


def distances(a):
    """All shortest path lengths by breadth-first layers. The graph must be connected."""
    n, links = len(a), a.astype(np.float32)
    dist = np.where(np.eye(n, dtype=bool), 0, -1)
    layer, step = np.eye(n, dtype=bool), 0
    while (dist < 0).any():
        step += 1
        layer = (links @ layer.astype(np.float32) > 0) & (dist < 0)
        if not layer.any():
            raise ValueError("the graph is not connected")
        dist[layer] = step
    return dist


def spectral(a):
    values = np.sort(np.linalg.eigvalsh(a.astype(float)))[::-1]
    shifted = np.abs(1 - values)
    nonzero = shifted[shifted > 1e-8]
    return {
        "lambda_2": values[1],
        "lambda_min": values[-1],
        "abs_gap": values[0] - max(values[1], -values[-1]),
        "energy": np.abs(values).mean(),
        "near_one": int((shifted < 0.1).sum()),
        # Log of the product of the nonzero eigenvalues of I - A (pseudo-determinant).
        "log_pdet": float(np.log(nonzero).sum()),
    }


def classic(a, groups):
    n, groups = len(a), np.asarray(groups)
    degree = a.sum(axis=1)
    same = groups[:, None] == groups[None, :]
    common = a @ a
    off = ~np.eye(n, dtype=bool)
    closed, inner = int((common * a).sum()), a * same
    dist = distances(a)
    member = np.eye(groups.max() + 1, dtype=np.int64)[groups]
    into = a @ member                       # ties of each node into each group
    foreign = into * (1 - member)
    return {
        "cross_share": float((a * ~same).sum() / a.sum()),
        "degree_sd": float(degree.std()),
        "transitivity": closed / int((degree * (degree - 1)).sum()),
        "triangles_inside": int(((inner @ inner) * inner).sum()) // 6,
        "squares": int((common * (common - 1) // 2)[off].sum()) // 4,
        "mean_distance": float(dist[off].mean()),
        "diameter": int(dist.max()),
        # With threshold 2, two ties into the same other group can carry a message there.
        "wide_nodes": float((foreign >= 2).any(axis=1).mean()),
        "wide_pairs": float((foreign >= 2).sum() / n),
    } | spectral(a)


def algebraic(a):
    group = k0(a.tolist())
    return {
        "k0_free_rank": group.free_rank,
        "k0_factors": len(group.torsion),
        "k0_log_order": group.log_order,
        "k0_log_exponent": group.log_exponent,
        "k0_rank_2": group.rank_at(2),
        "k0_rank_3": group.rank_at(3),
        "k0_rank_7": group.rank_at(7),
    }
