"""Threshold spreading on a simple undirected graph.

A node shares at step t+1 when at least k *distinct* neighbours shared by step t.
Sharing is permanent. Repeating a message never adds a second confirmation.

`run` handles one start. `run_batch` handles many starts of one graph at once.
Both optionally include *checkers*: people who also need `need` distinct origins
(default: k) behind the neighbours who already share (docs/model.md).

k and need are one number for everybody or one number per node. Directed graphs work
too: `run` reads from graph[i] the people who hear i, and `run_batch` counts in row i
the people whom i hears.
"""

import numpy as np


def neighbours(n, edges):
    """Neighbour sets of a simple graph given by canonical edges i < j."""
    if type(n) is not int or n < 1:
        raise ValueError("a graph needs at least one node")
    out = [set() for _ in range(n)]
    for i, j in edges:
        if not 0 <= i < j < n:
            raise ValueError(f"edge {(i, j)} is not canonical")
        if j in out[i]:
            raise ValueError(f"edge {(i, j)} appears twice")
        out[i].add(j)
        out[j].add(i)
    return out


def per_node(value, n, name="the threshold"):
    """A list with one positive integer per node, from one number or n numbers."""
    values = [value] * n if np.ndim(value) == 0 else list(value)
    if len(values) != n:
        raise ValueError(f"{name} needs one value per node")
    if any(isinstance(v, bool) or not isinstance(v, (int, np.integer)) or v < 1 for v in values):
        raise ValueError(f"{name} must be a positive integer")
    return [int(v) for v in values]


def _check_start(n, starters):
    if len(set(starters)) != len(starters) or any(not 0 <= i < n for i in starters):
        raise ValueError("starters must be distinct nodes of the graph")


def run(graph, starters, k, origins=None, checkers=(), need=None):
    """Step at which each node first shares, or -1.

    origins maps each starter to its origin (default: every starter is its own).
    A checker shares only if its sharing neighbours also carry at least `need` origins.
    """
    _check_start(len(graph), starters)
    k = per_node(k, len(graph))
    need = k if need is None else per_node(need, len(graph), "need")
    origins = {i: i for i in starters} if origins is None else origins
    checkers = set(checkers)
    when = [-1] * len(graph)
    carried = [frozenset()] * len(graph)
    for i in starters:
        when[i], carried[i] = 0, frozenset([origins[i]])
    count = [0] * len(graph)
    heard = [set() for _ in graph]
    front, step = list(starters), 0
    while front:
        touched = set()
        for i in front:
            for j in graph[i]:
                if when[j] < 0:
                    count[j] += 1
                    heard[j] |= carried[i]
                    touched.add(j)
        step += 1
        front = [j for j in touched
                 if count[j] >= k[j] and (j not in checkers or len(heard[j]) >= need[j])]
        for j in front:
            when[j], carried[j] = step, frozenset(heard[j])
    return when


def _spread_out(value, shape):
    """One number, one per node, or one per node and start, ready to compare with a matrix."""
    value = np.asarray(value)
    if value.dtype.kind not in "iu" or (value < 1).any():
        raise ValueError("thresholds must be positive integers")
    if value.shape not in ((), (shape[0],), tuple(shape)):
        raise ValueError("thresholds need one value per node, or per node and start")
    return value[:, None] if value.ndim == 1 else value


def run_batch(adjacency, active, k, origin_masks=None, checkers=None, need=None):
    """Same rule for many starts. Returns the step matrix (nodes x starts), -1 for never.

    active: boolean matrix, nodes x starts. origin_masks: integer bit masks of the
    same shape (bit o set when a starter carries origin o). checkers: boolean matrix.
    k and need: a number, one per node, or a matrix like `active`.
    """
    adjacency = np.asarray(adjacency, dtype=np.float32)
    active = np.array(active, dtype=bool)
    k = _spread_out(k, active.shape)
    need = k if need is None else _spread_out(need, active.shape)
    when = np.where(active, 0, -1).astype(np.int16)
    tracking = checkers is not None
    if tracking:
        n_origins = int(origin_masks.max()).bit_length()
        # A single layer per origin: does the node carry it?
        carried = np.stack([(origin_masks >> o) & 1 for o in range(n_origins)]).astype(bool)
    step = 0
    while True:
        step += 1
        ready = (adjacency @ active.astype(np.float32) >= k) & ~active
        if tracking:
            heard = np.stack([(adjacency @ (c & active).astype(np.float32)) > 0 for c in carried])
            ready &= ~checkers | (heard.sum(axis=0) >= need)
        if not ready.any():
            return when
        if tracking:
            carried |= heard & ready
        when[ready] = step
        active |= ready
