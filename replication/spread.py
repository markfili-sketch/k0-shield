"""Second implementation of the spreading rules, written from docs/model.md. Imports nothing
from src/k0shield. Slow on purpose: whole sets at every step."""


def spread(n, edges, starters, k, origins=None, checkers=()):
    origins = origins or {s: s for s in starters}
    links = {i: set() for i in range(n)}
    for a, b in edges:
        links[a].add(b)
        links[b].add(a)
    history = [set(starters)]
    carries = {s: {origins[s]} for s in starters}
    while True:
        sharing, new = history[-1], {}
        for person in set(range(n)) - sharing:
            friends = links[person] & sharing
            heard = set().union(*(carries[f] for f in friends))
            if len(friends) >= k and (person not in checkers or len(heard) >= k):
                new[person] = heard
        if not new:
            return [next((t for t, s in enumerate(history) if i in s), -1) for i in range(n)]
        carries.update(new)
        history.append(sharing | set(new))
