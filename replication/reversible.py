"""Second implementation of reversible sharing, written from docs/model.md. Imports nothing
from src/k0shield. One run at a time, with sets."""


def reversible(n, arcs, start, on, off, pinned=(), steps=1000):
    """arcs (i, j): j hears i. on, off: one number per person.

    Returns the list of sets of people sharing at each step, and the period of the final
    cycle (1 = still, 0 = cut by the limit). The list ends when a state comes back.
    """
    hears = {i: set() for i in range(n)}
    for i, j in arcs:
        hears[j].add(i)
    history = [frozenset(start) | frozenset(pinned)]
    while len(history) <= steps:
        now = history[-1]
        new = {i for i in range(n)
               if len(hears[i] & now) >= (off[i] if i in now else on[i])} | set(pinned)
        history.append(frozenset(new))
        if history[-1] in history[:-1]:
            return history, len(history) - 1 - history.index(history[-1])
    return history, 0


def settled(history, period, people):
    """Mean share of `people` sharing over the final cycle, or None if there is none."""
    if not period:
        return None
    people = set(people)
    return sum(len(s & people) for s in history[-period:]) / period / len(people)
