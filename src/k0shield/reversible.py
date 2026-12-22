"""Reversible sharing: people may stop. Kept apart from `threshold.py`, where sharing is permanent.

A resting person starts when at least `on` contacts share. A sharing person goes on while
at least `off` contacts share, 0 <= off <= on. off = 0 gives permanent sharing back.
The full state of every step is kept, because a first step of activation says nothing here.
See docs/model.md.
"""

from dataclasses import dataclass

import numpy as np

from .threshold import _spread_out


@dataclass(frozen=True, eq=False)
class History:
    """states[t, i, c]: does person i share at step t of run c?

    period[c]: 1 when run c stands still, p > 1 when its last p states repeat for ever, 0 when
    the step limit came first. A run cut by the limit has no final state.
    last[c]: step at which run c entered its final state or closed its first cycle.
    """
    states: np.ndarray
    period: np.ndarray
    last: np.ndarray

    def ever(self):
        return self.states.any(axis=0)

    def final(self):
        """Share of time each person spends sharing once the run has settled (nan if cut)."""
        out = np.full(self.states.shape[1:], np.nan)
        for c, (period, last) in enumerate(zip(self.period, self.last)):
            if period:
                out[:, c] = self.states[last - period + 1:last + 1, :, c].mean(axis=0)
        return out


def run(adjacency, start, on, off, pinned=None, steps=1000):
    """Many runs on one network. Row i of `adjacency` marks the people whom i hears.

    start, pinned: boolean matrices, people x runs. Pinned people share at every step.
    on, off: a number, one per person, or a matrix like `start`.
    """
    links = np.asarray(adjacency, dtype=np.float32)
    state = np.array(start, dtype=bool)
    pinned = np.zeros_like(state) if pinned is None else np.asarray(pinned, dtype=bool)
    if state.ndim != 2 or len(state) != len(links) or pinned.shape != state.shape:
        raise ValueError("start and pinned need one row per person and one column per run")
    state |= pinned
    on = _spread_out(on, state.shape)
    off = np.asarray(off)
    if off.dtype.kind not in "iu" or (off < 0).any():
        raise ValueError("off must be a whole number, 0 or more")
    off = _spread_out(off + 1, state.shape) - 1
    if (off > on).any():
        raise ValueError("off must not be larger than on")
    runs = state.shape[1]
    states, seen = [state], [{state[:, c].tobytes(): 0} for c in range(runs)]
    period, last = np.zeros(runs, dtype=int), np.full(runs, steps)
    open_runs = set(range(runs))
    for step in range(1, steps + 1):
        count = links @ state.astype(np.float32)
        state = np.where(state, count >= off, count >= on) | pinned
        states.append(state)
        for c in sorted(open_runs):
            key = state[:, c].tobytes()
            if key in seen[c]:
                period[c], last[c] = step - seen[c][key], step
                open_runs.remove(c)
            else:
                seen[c][key] = step
        if not open_runs:
            break
    return History(np.array(states), period, last)


def loop(adjacency, order, levels, on, off, steps=1000):
    """Pin more and more people, then release them in the same order.

    order: people x runs, the order in which each run pins them. levels: growing numbers of
    pinned people. Every level starts from the state in which the previous one ended.
    Returns the final share of people sharing, on the way up and on the way down: two
    arrays, levels x runs. Runs that alternate between states go on from their last one.
    """
    if list(levels) != sorted(set(levels)) or levels[0] < 0 or levels[-1] > len(order):
        raise ValueError("levels must grow and stay within the listed people")
    if not np.all(np.asarray(off) > 0):
        raise ValueError("with off = 0 nobody ever stops: the loop would only repeat that")
    n, runs = len(adjacency), np.asarray(order).shape[1]
    state, tables = np.zeros((n, runs), dtype=bool), []
    for path in (levels, levels[::-1]):
        rows = []
        for level in path:
            pinned = np.zeros((n, runs), dtype=bool)
            np.put_along_axis(pinned, np.asarray(order)[:level], True, axis=0)
            history = run(adjacency, state, on, off, pinned, steps)
            state = history.states[-1]
            rows.append(history.final().mean(axis=0))
        tables.append(rows)
    return np.array(tables[0]), np.array(tables[1][::-1])
