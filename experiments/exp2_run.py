"""EXP-2: when does counting origins beat counting reports, and when does it stop?

python experiments/exp2_run.py results/exp2-main --seed 500000 --size 2000
"""

import argparse
import csv
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from k0shield.episodes import GROUPS, MINUTES, damage, episode
from k0shield.provenance import Stream

FALSE_ALARMS = 0.05
LOST = (0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 0.95)
FALSE_ORIGIN = (0.0, 0.05, 0.1, 0.2, 0.4)
KINDS = ("campaign", "newsletter", "echo", "quiet")
SCORES = ("N", "H_G", "U", "U_high", "H_S", "all")


def path(task):
    """Values at the end of each minute, everything seen so far: minutes x measures."""
    seed, kind, lost, false_origin = task
    stream = Stream(damage(episode(seed, kind), seed, lost, false_origin), GROUPS)
    out, before = [], None
    for minute in range(1, MINUTES + 1):
        now = (0, minute)
        m = stream.measure(*now, previous=before)
        value = lambda k: 0.0 if m[k].value is None else float(m[k].value)
        speed = m["V"].value or (0.0, 0.0)
        out.append([value("N"), value("H_G"), value("U"), value("U_high"), value("H_S"), *speed])
        before = now
    return out


def paths(pool, seed, size, kind, lost=0.0, false_origin=0.0):
    tasks = [(seed + i, kind, lost, false_origin) for i in range(size)]
    return np.array(pool.map(path, tasks, chunksize=25))


def scores(values, model):
    """Running maximum of every score: an alarm stays on."""
    flat = np.delete(values, 3, axis=2).reshape(-1, 6)       # the model uses N, H_G, U, H_S, V
    together = model.decision_function(flat).reshape(values.shape[:2])
    stacked = np.concatenate([values[:, :, :5], together[:, :, None]], axis=2)
    return np.maximum.accumulate(stacked, axis=1)


def limits(negatives):
    """Alarm strictly above the smallest limit with at most 5% false alarms."""
    final = np.sort(negatives[:, -1, :], axis=0)
    return final[int(np.ceil((1 - FALSE_ALARMS) * len(final))) - 1]


def summary(kinds, limit, rng):
    alarm = {k: s > limit for k, s in kinds.items()}
    rate = {k: a[:, -1, :].mean(axis=0) for k, a in alarm.items()}
    minute = np.where(alarm["campaign"].any(axis=1), alarm["campaign"].argmax(axis=1) + 1, np.nan)
    rows = []
    for j, name in enumerate(SCORES):
        both = ~np.isnan(minute[:, j]) & ~np.isnan(minute[:, 0])
        gain = alarm["campaign"][:, -1, j].astype(float) - alarm["campaign"][:, -1, 0]
        draws = gain[rng.integers(len(gain), size=(2000, len(gain)))].mean(axis=1)
        low, high = np.quantile(draws, [0.025, 0.975])
        negatives = np.concatenate([alarm["echo"][:, -1, j], alarm["quiet"][:, -1, j]])
        rows.append({
            "score": name, "limit": limit[j], "detected": rate["campaign"][j],
            "gain_over_N": gain.mean(), "gain_low": low, "gain_high": high,
            "false_alarms": negatives.mean(), "echo": rate["echo"][j], "quiet": rate["quiet"][j],
            "newsletter": rate["newsletter"][j], "both_detected": int(both.sum()),
            "minutes_earlier_than_N":
                float((minute[both, 0] - minute[both, j]).mean()) if both.any() else ""})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True, help="episodes per kind and stage")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    learn, tune, test = (args.seed + i * 100000 for i in range(3))
    rng, rows = np.random.default_rng(args.seed), []
    with Pool(args.workers) as pool:
        def stage(seed, kinds=KINDS, **level):
            return {k: paths(pool, seed, args.size, k, **level) for k in kinds}
        first = stage(learn, ("campaign", "echo", "quiet"))
        x = np.concatenate([np.delete(first[k], 3, axis=2)[:, 4::5].reshape(-1, 6) for k in first])
        y = np.repeat([k == "campaign" for k in first], args.size * (MINUTES // 5))
        model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(x, y)
        clean = None
        for lost, false_origin in ([(v, 0.0) for v in LOST] + [(0.0, v) for v in FALSE_ORIGIN[1:]]):
            level = {"lost": lost, "false_origin": false_origin}
            tuned = {k: scores(v, model) for k, v in
                     stage(tune, ("echo", "quiet"), **level).items()}
            matched = limits(np.concatenate(list(tuned.values())))
            clean = matched if clean is None else clean
            found = {k: scores(v, model) for k, v in stage(test, **level).items()}
            for name, limit in (("same quality", matched), ("clean data", clean)):
                rows += [level | {"limits_from": name} | r for r in summary(found, limit, rng)]
    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "detection.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: format(v, ".6g") if isinstance(v, float) else v
                          for k, v in r.items()} for r in rows)
    (args.out / "manifest.json").write_text(json.dumps({
        "seed": args.seed, "episodes per kind and stage": args.size,
        "stages": ["learn", "tune", "test"]}, indent=2) + "\n")


if __name__ == "__main__":
    main()
