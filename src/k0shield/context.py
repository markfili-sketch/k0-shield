"""Stage 3: what if part of this network checked origins? A side experiment, needs numpy.

The threshold model on an observed network, with a growing share of checkers. The result is a
scenario of a model (`heuristic`), never a signal: stages 2 and 4 do not read it.
"""

import numpy as np

from .threshold import neighbours, run_batch

SHARES = tuple(i / 10 for i in range(11))


def context(data, origins=1, runs=200, seed=0):
    """Mean share of non-starters reached, for each share of random checkers."""
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError('unknown file version: expected "version": 1')
    if set(data) - {"note"} != {"version", "nodes", "edges", "starters", "k"}:
        raise ValueError("the file needs exactly nodes, edges, starters and k")
    n, starters, k = len(data["nodes"]), data["starters"], data["k"]
    graph = neighbours(n, [tuple(e) for e in data["edges"]])
    if type(k) is not int or k < 1:
        raise ValueError("the threshold must be a positive integer")
    if not starters or len(set(starters)) != len(starters) or not all(0 <= s < n for s in starters):
        raise ValueError("starters must be distinct nodes of the network")
    if not 1 <= origins <= len(starters):
        raise ValueError("origins must be between 1 and the number of starters")
    if len(starters) == n:
        raise ValueError("nobody is left to reach")
    adjacency = np.zeros((n, n), dtype=np.float32)
    for i, near in enumerate(graph):
        adjacency[i, list(near)] = 1
    luck = np.random.default_rng(seed).random((n, runs))
    rank = luck.argsort(axis=0).argsort(axis=0)
    active = np.zeros((n, runs), dtype=bool)
    masks = np.zeros((n, runs), dtype=np.int64)
    for i, s in enumerate(starters):
        active[s], masks[s] = True, 1 << i % origins
    others = np.setdiff1d(np.arange(n), starters)
    rows = []
    for share in SHARES:
        reached = (run_batch(adjacency, active, k, masks, rank < round(share * n))[others] >= 0
                   ).mean(axis=0)
        rows.append({"checkers": share, "reached": float(reached.mean()),
                     "low": float(np.quantile(reached, 0.1)),
                     "high": float(np.quantile(reached, 0.9)), "state": "heuristic"})
    return rows
