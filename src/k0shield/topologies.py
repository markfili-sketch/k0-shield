"""Networks with uneven degrees, directed networks, and networks steered to a chosen number of
triangles and a chosen mean distance.

`networks.py` keeps the generators of EXP-1 to EXP-4 as they were.
"""

import math
import random
from dataclasses import dataclass

import numpy as np

from .networks import RESTARTS, GenerationError, Network, connected


@dataclass(frozen=True)
class Directed:
    """Arcs (i, j): j hears i."""
    arcs: tuple
    groups: tuple

    @property
    def n(self):
        return len(self.groups)


def hears(net):
    """Matrix with 1 in row j, column i when j hears i. Symmetric for mutual ties."""
    a = np.zeros((net.n, net.n), dtype=np.int64)
    directed = isinstance(net, Directed)
    for i, j in net.arcs if directed else net.edges:
        a[j, i] = 1
        if not directed:
            a[i, j] = 1
    return a


# ---------------------------------------------------------------- uneven degrees and directions

def _grow(rng, sizes, ties, share, spread, closure, mutual, directed, silent):
    """One attempt. Ties are placed one by one; `hear[j]` holds the people whom j hears."""
    groups = [g for g, size in enumerate(sizes) for _ in range(size)]
    n = len(groups)
    # Attractiveness: log-normal weights. spread = 0 makes everybody alike.
    weight = [math.exp(spread * rng.gauss(0, 1)) for _ in range(n)]
    quiet = set(rng.sample(range(n), silent))          # people whom nobody hears
    hear, heard = [set() for _ in range(n)], [set() for _ in range(n)]
    pools = {}
    for g in range(len(sizes)):
        for cross in (False, True):
            pool = [i for i in range(n) if (groups[i] != g) == cross and i not in quiet]
            total, sums = 0.0, []
            for i in pool:
                total += weight[i]
                sums.append(total)
            pools[g, cross] = pool, sums
    # Listeners: everybody hears at least `floor` people, the rest goes by weight.
    floor = 2
    listeners = [i for i in range(n) for _ in range(floor)]
    listeners += rng.choices(range(n), [weight[i] if not directed else 1.0 for i in range(n)],
                             k=ties - len(listeners))
    rng.shuffle(listeners)
    crossing = [t < round(share * ties) for t in range(ties)]
    rng.shuffle(crossing)

    def allowed(j, i, cross):
        return i != j and i not in hear[j] and i not in quiet and (groups[i] != groups[j]) == cross

    for j, cross in zip(listeners, crossing):
        for attempt in range(200):
            found, luck = None, rng.random()
            if attempt < 20 and directed and luck < mutual:
                options = [i for i in sorted(heard[j]) if allowed(j, i, cross)]
                found = rng.choice(options) if options else None
            elif attempt < 20 and luck < mutual + closure and hear[j]:
                middle = rng.choice(sorted(hear[j]))
                options = [i for i in sorted(hear[middle]) if allowed(j, i, cross)]
                found = rng.choice(options) if options else None
            if found is None:
                pool, sums = pools[groups[j], cross]
                found = rng.choices(pool, cum_weights=sums)[0]
            if allowed(j, found, cross):
                break
        else:
            return None
        hear[j].add(found)
        heard[found].add(j)
        if not directed:
            hear[found].add(j)
            heard[j].add(found)
    if not directed:
        edges = tuple(sorted((i, j) for j in range(n) for i in hear[j] if i < j))
        return Network(edges, tuple(groups)) if connected(n, edges) else None
    # Nobody is a sink unless declared: a person whom nobody hears takes over one arc of a
    # person heard by several, with the same listener and the same kind of tie.
    for i in range(n):
        if heard[i] or i in quiet:
            continue
        options = [(j, old) for j in range(n) for old in sorted(hear[j])
                   if len(heard[old]) > 1 and i != j
                   and (groups[old] != groups[j]) == (groups[i] != groups[j])]
        if not options:
            return None
        j, old = rng.choice(options)
        hear[j].remove(old)
        heard[old].remove(j)
        hear[j].add(i)
        heard[i].add(j)
    arcs = tuple(sorted((i, j) for j in range(n) for i in hear[j]))
    return Directed(arcs, tuple(groups)) if connected(n, arcs) else None


def uneven(seed, share, spread, closure=0.0, sizes=(50,) * 4, degree=8, directed=False,
           mutual=0.0, silent=0):
    """A network with uneven degrees and exactly round(share * ties) cross-group ties.

    spread: how unequal people are (0 to about 1). closure: chance that a tie goes to a
    contact of a contact. degree: mean number of contacts, or of people heard if directed.
    mutual: chance that an arc answers an existing one. silent: people whom nobody hears.
    """
    if not 0 < share < 1 or spread < 0 or not 0 <= closure + mutual <= 1:
        raise ValueError("share must lie in (0, 1), closure and mutual must be probabilities")
    if (mutual or silent) and not directed:
        raise ValueError("mutual and silent belong to directed networks")
    n = sum(sizes)
    ties = n * degree if directed else n * degree // 2
    for restart in range(RESTARTS):
        rng = random.Random(f"uneven/{seed}/{restart}")
        net = _grow(rng, sizes, ties, share, spread, closure, mutual, directed, silent)
        if net:
            return net
    raise GenerationError(f"no valid network for seed {seed}")


# ---------------------------------------------------------------- triangles and distance apart

def _slots(friends):
    """Neighbour table of equal width. Empty slots point to the person itself."""
    width = max(map(len, friends))
    return np.array([sorted(f) + [i] * (width - len(f)) for i, f in enumerate(friends)])


def total_distance(slots):
    """Sum of all distances of a connected graph, or None if it is not connected.

    Each person holds one bit per person already reached; a step joins the neighbours' bits.
    """
    n = len(slots)
    bits = np.zeros((n, (n + 63) // 64), dtype=np.uint64)
    bits[np.arange(n), np.arange(n) // 64] = np.uint64(1) << (np.arange(n) % 64).astype(np.uint64)
    total, missing = 0, n * n - n
    while missing:
        total += missing                         # each pair still apart adds one more step
        bits |= np.bitwise_or.reduce(bits[slots], axis=1)
        left = n * n - int(np.bitwise_count(bits).sum())
        if left == missing:
            return None
        missing = left
    return total


def steer(net, seed, triangles, distance, tolerance=(10, 0.01), steps=40000):
    """Swap ties until the network has the wanted triangles inside groups and mean distance.

    Every swap (a,b),(c,d) -> (a,d),(c,b) has a and c in one group, b and d in one group. So
    every person keeps the number of ties into each group, and only the arrangement changes. Simulated
    annealing on the two gaps, measured in units of the tolerance. Returns a Network, or
    raises GenerationError if the wanted pair is not reached.
    """
    rng = random.Random(f"steer/{seed}")
    groups, n = net.groups, net.n
    edges = list(net.edges)
    friends = [set(np.flatnonzero(row).tolist()) for row in hears(net)]
    slots = _slots(friends)

    def replace(u, old, new):
        slots[u, np.flatnonzero(slots[u] == old)[0]] = new

    count = _inside(friends, groups)
    pairs = n * (n - 1)
    mean = total_distance(slots) / pairs
    gap = lambda t, d: abs(t - triangles) / tolerance[0] + abs(d - distance) / tolerance[1]
    now = gap(count, mean)
    kinds = {}                       # places of the ties between each pair of groups
    for place, (i, j) in enumerate(edges):
        edges[place] = (i, j) if groups[i] <= groups[j] else (j, i)
        kinds.setdefault(tuple(sorted((groups[i], groups[j]))), []).append(place)
    kind = [kinds[groups[i], groups[j]] for i, j in edges]
    for step in range(steps):
        if abs(count - triangles) <= tolerance[0] and abs(mean - distance) <= tolerance[1]:
            return Network(tuple(sorted((min(e), max(e)) for e in edges)), groups)
        heat = 2.0 * (1 - step / steps) ** 2 + 0.05
        x = rng.randrange(len(edges))
        y = rng.choice(kind[x])
        (p, q), (r, s) = edges[x], edges[y]
        if groups[p] == groups[q] and rng.random() < 0.5:
            r, s = s, r
        if len({p, q, r, s}) < 4 or s in friends[p] or q in friends[r]:
            continue
        change = 0
        for u, v, sign in ((p, q, -1), (r, s, -1), (p, s, 1), (r, q, 1)):
            if sign < 0:
                friends[u].remove(v)
                friends[v].remove(u)
            if groups[u] == groups[v]:
                change += sign * sum(groups[w] == groups[u] for w in friends[u] & friends[v])
            if sign > 0:
                friends[u].add(v)
                friends[v].add(u)
        # The distance is slow to compute: skip it when the triangles alone rule the swap out.
        limit = now - heat * math.log(1 - rng.random())
        accept = abs(count + change - triangles) / tolerance[0] <= limit
        if accept:
            moves = ((p, q, s), (s, r, p), (r, s, q), (q, p, r))
            for u, old, new in moves:
                replace(u, old, new)
            total = total_distance(slots)
            accept = total is not None and gap(count + change, total / pairs) <= limit
            if not accept:
                for u, old, new in moves:
                    replace(u, new, old)
        if accept:
            count, mean = count + change, total / pairs
            now = gap(count, mean)
            edges[x], edges[y] = (p, s), (r, q)
        else:
            for u, v in ((p, s), (r, q)):
                friends[u].remove(v)
                friends[v].remove(u)
            for u, v in ((p, q), (r, s)):
                friends[u].add(v)
                friends[v].add(u)
    raise GenerationError(f"triangles {triangles}, distance {distance} not reached: "
                          f"{count}, {mean:.3f}")


def _inside(friends, groups):
    """Triangles whose three people belong to one group."""
    return sum(groups[w] == groups[u] for u in range(len(friends)) for v in friends[u]
               if v > u and groups[u] == groups[v] for w in friends[u] & friends[v] if w > v)
