"""Synthetic networks: groups, fixed degrees, a chosen share of cross-group ties.

`grouped` starts from ring lattices (or from random ties) and only makes swaps
that keep every degree. `inner` then replaces a share of the ties *inside*
groups and leaves every cross-group tie alone, as in SOCIAL MATTER study 3.
"""

import random
from dataclasses import dataclass

TRIES_PER_EDGE = 400
RESTARTS = 20


class GenerationError(RuntimeError):
    """No valid network within the stopping rule."""


@dataclass(frozen=True)
class Network:
    edges: tuple
    groups: tuple

    @property
    def n(self):
        return len(self.groups)


def lattice(sizes, degrees):
    edges, start = [], 0
    for size, degree in zip(sizes, degrees):
        if degree % 2 or not 0 < degree < size:
            raise ValueError("degrees must be even, positive and below the group size")
        edges += [tuple(sorted((start + i, start + (i + d) % size)))
                  for i in range(size) for d in range(1, degree // 2 + 1)]
        start += size
    return edges


def _swap(edges, rng, accept, done):
    """Degree-preserving double swaps. Returns True once `done()` holds."""
    present = set(edges)
    for _ in range(TRIES_PER_EDGE * len(edges)):
        if done():
            return True
        x, y = rng.randrange(len(edges)), rng.randrange(len(edges))
        (a, b), (c, d) = edges[x], edges[y]
        if rng.random() < 0.5:
            c, d = d, c
        if len({a, b, c, d}) < 4:
            continue
        e, f = (min(a, c), max(a, c)), (min(b, d), max(b, d))
        if e in present or f in present or not accept(edges[x], edges[y], e, f):
            continue
        present -= {edges[x], edges[y]}
        present |= {e, f}
        edges[x], edges[y] = e, f
    return done()


def connected(n, edges):
    links = [[] for _ in range(n)]
    for i, j in edges:
        links[i].append(j)
        links[j].append(i)
    seen, todo = {0}, [0]
    while todo:
        for j in links[todo.pop()]:
            if j not in seen:
                seen.add(j)
                todo.append(j)
    return len(seen) == n


def _attempt(rng, sizes, degrees, share, inner, start):
    groups = tuple(g for g, size in enumerate(sizes) for _ in range(size))
    edges = lattice(sizes, degrees)
    crosses = lambda e: groups[e[0]] != groups[e[1]]
    if start == "random":
        left = [10 * len(edges)]

        def mix(*_):
            left[0] -= 1
            return True
        _swap(edges, rng, mix, lambda: left[0] <= 0)
    elif start != "lattice":
        raise ValueError(f"unknown start: {start}")
    cross = [sum(map(crosses, edges))]
    target = round(share * len(edges))
    way = 1 if cross[0] < target else -1

    def toward(old1, old2, new1, new2):
        gain = crosses(new1) + crosses(new2) - crosses(old1) - crosses(old2)
        if gain * way <= 0:
            return False
        cross[0] += gain
        return True
    if not _swap(edges, rng, toward, lambda: (cross[0] - target) * way >= 0):
        return None
    if inner:
        original = {e for e in edges if not crosses(e)}
        gone, goal = [0], inner * len(original)

        def inside(old1, old2, new1, new2):
            if crosses(old1) or crosses(old2) or groups[old1[0]] != groups[old2[0]]:
                return False
            gone[0] += ((old1 in original) + (old2 in original)
                        - (new1 in original) - (new2 in original))
            return True
        if not _swap(edges, rng, inside, lambda: gone[0] >= goal):
            return None
    edges.sort()
    return Network(tuple(edges), groups) if connected(len(groups), edges) else None


def grouped(seed, share, inner=0.0, sizes=(50,) * 4, degrees=(8,) * 4, start="lattice"):
    """One connected network, or GenerationError. Same arguments, same network."""
    if not 0 < share < 1 or not 0 <= inner < 1:
        raise ValueError("share must lie in (0, 1) and inner in [0, 1)")
    for restart in range(RESTARTS):
        network = _attempt(random.Random(f"{seed}/{restart}"), sizes, degrees, share, inner, start)
        if network:
            return network
    raise GenerationError(f"no valid network for seed {seed}")
