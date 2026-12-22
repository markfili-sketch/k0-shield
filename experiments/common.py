"""Shared by EXP-6 to EXP-9: starts, threshold mixes, intervals, saving."""

import csv
import gzip
import io
import json

import numpy as np

DRAWS = 10000
# Shares of people with threshold 1, 2 and 3. The mean threshold is always 2.
MIXES = {"same": (0.0, 1.0, 0.0), "mild": (0.1, 0.8, 0.1), "strong": (0.25, 0.5, 0.25)}


def starters(rng, groups, count, starts):
    """Boolean columns of `count` distinct starters of one group, groups in rotation."""
    groups = np.asarray(groups)
    members = [np.flatnonzero(groups == g) for g in range(groups.max() + 1)]
    active, home = np.zeros((len(groups), starts), dtype=bool), np.arange(starts) % len(members)
    for c in range(starts):
        active[rng.choice(members[home[c]], count, replace=False), c] = True
    return active, home


def thresholds(luck, mix):
    """Exact shares of thresholds 1, 2, 3. `luck` (people x runs) decides who gets which."""
    n = len(luck)
    ones, twos, _ = (round(n * s) for s in MIXES[mix])
    ranks = luck.argsort(axis=0, kind="stable").argsort(axis=0, kind="stable")
    # The easy and the hard ends of the same ranking: a wider mix keeps the narrower one inside.
    return np.where(ranks < ones, 1, np.where(ranks < ones + twos, 2, 3))


def outside(when, groups, home):
    """Share of the people outside the first group who ever share, for each start."""
    foreign = np.asarray(groups)[:, None] != home[None, :]
    return ((when >= 0) & foreign).sum(axis=0) / foreign.sum(axis=0)


def interval(values, rng, level=0.95):
    """Mean and bootstrap interval over networks (first axis)."""
    values = np.asarray(values, dtype=float)
    draws = np.concatenate([values[rng.integers(len(values), size=(1000, len(values)))].mean(axis=1)
                            for _ in range(DRAWS // 1000)])
    low, high = np.quantile(draws, [(1 - level) / 2, (1 + level) / 2])
    return {"mean": values.mean(), "low": low, "high": high, "level": level}


def rounded(value):
    if isinstance(value, dict):
        return {str(k): rounded(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [rounded(v) for v in value]
    if isinstance(value, (bool, str, type(None))):
        return value
    return int(value) if isinstance(value, (int, np.integer)) else round(float(value), 5)


def save_json(path, data):
    path.write_text(json.dumps(rounded(data), indent=1) + "\n")


def save_table(path, rows):
    """CSV, compressed when the name ends in .gz. The same rows always give the same bytes."""
    columns = list(dict.fromkeys(c for r in rows for c in r))
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, columns, lineterminator="\n", restval="")
    writer.writeheader()
    writer.writerows({k: format(v, ".8g") if isinstance(v, (float, np.floating)) else v
                      for k, v in r.items()} for r in rows)
    data = text.getvalue().encode()
    if path.suffix != ".gz":
        path.write_bytes(data)
        return
    with open(path, "wb") as raw, gzip.GzipFile("", "wb", 9, raw, mtime=0) as out:
        out.write(data)
