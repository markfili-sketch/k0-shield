"""EXP-10: do origins ring earlier than volume, at the same rate of false alarms?

python experiments/exp10_run.py results/exp10-main --seed 1500000 --size 2000
"""

import argparse
import csv
import json
import random
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from k0shield.provenance import UNKNOWN, Event, Stream

# end: steps of an episode. lag: steps between the two values that V compares.
DOMAINS = {
    "cyber": {"groups": "ABCDEFGH", "end": 60, "lag": 10, "scale": (5, 30),
              "lost": 0.3, "false_origin": 0.02, "worse": 0.10,
              "kinds": ("campaign", "echo", "quiet", "newsletter")},
    "information": {"groups": "ABCDE", "end": 72, "lag": 12, "scale": (10, 40),
                    "lost": 0.6, "false_origin": 0.05, "worse": 0.15,
                    "kinds": ("event", "rumour", "small", "forged")}}
SIZES = {"campaign": (20, 160), "newsletter": (20, 160), "echo": (5, 120), "quiet": (0, 9),
         "event": (30, 300), "rumour": (10, 240), "small": (0, 15), "forged": (10, 240)}
TUNED, ALLOWED, UNSAFE = 0.04, 0.05, 0.10
COLUMNS = ("N", "rise", "H_G", "U", "H_S", "V_U", "V_G")
SCORES = {"N": None, "volume model": (0, 1, 2), "U": None, "U, H_S, V": (3, 4, 5, 6)}
DRAWS = 2000


def episode(seed, domain, kind, false_origin=None):
    """One invented episode as the records show it, after the damage to its provenance."""
    d, rng = DOMAINS[domain], random.Random(f"exp10/{domain}/{kind}/{seed}")
    n, scale, times = rng.randint(*SIZES[kind]), rng.uniform(*d["scale"]), []
    while len(times) < n:
        t = rng.expovariate(1 / scale)
        if t < d["end"]:
            times.append(t)
    times.sort()
    active = rng.sample(d["groups"], rng.randint(2, len(d["groups"])))
    if kind in ("echo", "rumour", "forged"):
        early = min(n, 10 if kind == "echo" else 20)
        origins = {0} | {rng.randrange(early) for _ in range(rng.randint(0, 2 if kind == "echo" else 3))}
        if kind == "forged":            # ten invented witnesses, placed as real ones would be
            origins |= set(rng.sample(range(n), min(n, 10)))
    else:
        share = {"quiet": 1.0, "small": 0.5}.get(kind) or (
            rng.uniform(0.05, 0.3) if kind == "event" else rng.uniform(0.2, 0.8))
        origins = {0} | {i for i in range(n) if rng.random() < share}
    false_origin = d["false_origin"] if false_origin is None else false_origin
    out = []
    for i in range(n):
        group, source = rng.choice(active), rng.randrange(i) if i else 0
        gone, faked = rng.random() < d["lost"], rng.random() < false_origin
        parent = UNKNOWN if gone else None if i in origins or faked else str(source)
        out.append(Event(str(i), times[i], group, parent))
    return out


def path(task):
    """Values at every step, steps x COLUMNS. A missing value adds no evidence to a score."""
    domain, d = task[1], DOMAINS[task[1]]
    stream, rows = Stream(episode(*task), d["groups"]), []
    for step in range(1, d["end"] + 1):
        old = step - d["lag"]
        m = stream.measure(0, step, previous=(0, old) if old > 0 else None)
        now = [m[k].value or 0 for k in ("N", "H_G", "U", "H_S")]
        before = rows[old - 1] if old > 0 else (0,) * 7
        # Before the first lag has passed, the change is counted from an empty record.
        speed = m["V"].value or (now[2] / d["lag"], len({e.group for e in stream.window(0, step)})
                                 / d["lag"])
        rows.append([now[0], (now[0] - before[0]) / d["lag"], now[1], now[2], now[3], *speed])
    return rows


def ring(values, models, limit=None):
    """Highest score so far, or the first step above the limit (0 for never)."""
    flat = values.reshape(-1, len(COLUMNS))
    scores = np.stack([values[:, :, COLUMNS.index(name)] if use is None else
                       models[name].decision_function(flat[:, use]).reshape(values.shape[:2])
                       for name, use in SCORES.items()], axis=2)
    if limit is None:
        return scores.max(axis=1)
    above = scores > limit
    return np.where(above.any(axis=1), above.argmax(axis=1) + 1, 0)


def interval(x, rng):
    """95% bootstrap interval of a mean."""
    if len(x) < 2:
        return "", ""
    means = [x[rng.integers(len(x), size=len(x))].mean() for _ in range(DRAWS)]
    return [float(q) for q in np.quantile(means, [0.025, 0.975])]


def rows_for(found, domain, quality, limits, end, rng):
    good, *bad, apart = DOMAINS[domain]["kinds"]
    calm = np.concatenate([found[k] > 0 for k in bad])
    volume, out = found[good][:, 0], []
    for j, name in enumerate(SCORES):
        mine = found[good][:, j]
        both = (mine > 0) & (volume > 0)
        lead = (volume - mine)[both].astype(float)
        gain = (mine > 0).astype(float) - (volume > 0)
        # Steps left when the alarm rings: a missed episode has none.
        spare = lambda w: np.where(w > 0, end - w, 0).astype(float)
        saved = spare(mine) - spare(volume)
        low, high = interval(lead, rng)
        gain_low, gain_high = interval(gain, rng)
        saved_low, saved_high = interval(saved, rng)
        out.append({"domain": domain, "quality": quality, "score": name, "limit": float(limits[j]),
                    "detected": float((mine > 0).mean()), "missed": int((mine == 0).sum()),
                    "false_alarms": float(calm[:, j].mean()),
                    **{f"rings_{i}": float((found[k][:, j] > 0).mean())
                       for i, k in enumerate((*bad, apart), 1)},
                    "detected_minus_N": float(gain.mean()), "gain_low": gain_low,
                    "gain_high": gain_high, "both": int(both.sum()),
                    "lead": float(lead.mean()) if both.any() else "", "lead_low": low,
                    "lead_high": high, "saved": float(saved.mean()), "saved_low": saved_low,
                    "saved_high": saved_high})
    return out


def verdict(rows, domain):
    """The rule of docs/protocol-exp10.md."""
    row = {(r["quality"], r["score"]): r for r in rows if r["domain"] == domain}
    ours, volume = row["same", "U, H_S, V"], row["same", "N"]
    checks = {"false alarms at most 5%": max(ours["false_alarms"], volume["false_alarms"]) <= ALLOWED,
              "earlier on episodes both detect": ours["both"] > 1 and ours["lead_low"] > 0,
              "more detected": ours["gain_low"] > 0,
              "safe when copies pass for origins more often":
                  row["worse", "U, H_S, V"]["false_alarms"] <= UNSAFE}
    return checks | {"passed": all(checks.values())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True, help="episodes per kind and stage")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    rng, rows, kept = np.random.default_rng(args.seed), [], {}
    with Pool(args.workers) as pool:
        def stage(number, domain, kinds, false_origin=None):
            first = args.seed + 100000 * number
            return {k: np.array(pool.map(path, [(s, domain, k, false_origin) for s in
                                                range(first, first + args.size)], chunksize=20),
                                dtype=float) for k in kinds}
        for domain, d in DOMAINS.items():
            learn = stage(0, domain, d["kinds"][:3])
            x = np.concatenate([v[:, 4::5].reshape(-1, len(COLUMNS)) for v in learn.values()])
            y = np.repeat([1, 0, 0], len(x) // 3)
            models = {name: make_pipeline(StandardScaler(), LogisticRegression(
                tol=1e-8, max_iter=5000)).fit(x[:, use], y) for name, use in SCORES.items() if use}
            calm = np.sort(np.concatenate([ring(v, models) for v in
                                           stage(1, domain, d["kinds"][1:3]).values()]), axis=0)
            limits = calm[int(np.ceil((1 - TUNED) * len(calm))) - 1]
            for quality, false_origin in (("same", None), ("worse", d["worse"])):
                kept[domain, quality] = stage(2, domain, d["kinds"], false_origin)
                found = {k: ring(v, models, limits) for k, v in kept[domain, quality].items()}
                rows += rows_for(found, domain, quality, limits, d["end"], rng)
            if domain == "cyber":
                other = models, limits
    # Rule 4 of the contracts: what if the limits of one domain are used on the other?
    found = {k: ring(v, *other) for k, v in kept["information", "same"].items()}
    rows += rows_for(found, "information", "limits of cyber", other[1], 72, rng)
    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "early.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: format(v, ".6g") if isinstance(v, float) else v
                          for k, v in r.items()} for r in rows)
    (args.out / "verdict.json").write_text(json.dumps(
        {"seed": args.seed, "episodes per kind and stage": args.size,
         "gate 3": {d: verdict(rows, d) for d in DOMAINS}}, indent=2) + "\n")


if __name__ == "__main__":
    main()
