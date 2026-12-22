"""EXP-1, analysis: do K-theory measures improve predictions over classic ones?

python experiments/exp1_analyze.py results/exp1-main            the frozen analysis
python experiments/exp1_analyze.py results/exp1-pilot --pilot   compare learners on the pilot
"""

import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from k0shield.measures import B1, B2, B3, K0_MEASURES

OUTCOMES = ("cascade_k2s3", "cascade_k2s5", "cascade_k3s10", "outside_k2s3")
PRIMARY = "cascade_k2s3"
EARLY = ("active_1", "active_2", "out_2", "start_ties", "start_common", "start_triangles")
DRAWS = 10000
THRESHOLD = 1.0     # points of mean absolute error


def learner(name, seed=0):
    return {
        "trees": lambda: ExtraTreesRegressor(400, min_samples_leaf=3, max_features=0.5,
                                             random_state=seed, n_jobs=4),
        "boosting": lambda: HistGradientBoostingRegressor(
            learning_rate=0.05, max_iter=250, max_leaf_nodes=15, random_state=seed),
        "ridge": lambda: make_pipeline(StandardScaler(), PolynomialFeatures(2, include_bias=False),
                                       StandardScaler(), RidgeCV(np.logspace(-2, 4, 13))),
    }[name]()


def load(path):
    with gzip.open(path, "rt") as file:
        rows = [r for r in csv.DictReader(file) if not r.get("error")]
    return {c: np.array([r[c] for r in rows]) if c == "family"
            else np.array([float(r[c] or "nan") for r in rows]) for c in rows[0]}


def table(data, columns):
    return np.column_stack([data[c] for c in columns])


def errors(x_train, y_train, x_test, y_test, name):
    """Absolute errors in points. Predictions are kept inside 0 and 100."""
    prediction = learner(name).fit(x_train, y_train).predict(x_test)
    return np.abs(np.clip(prediction, 0, 100) - y_test)


def gain(before, after, rng, cluster=None):
    """Mean fall of the error with its 95% bootstrap interval over networks."""
    fall = before - after
    if cluster is not None:
        _, where = np.unique(cluster, return_inverse=True)
        fall = np.bincount(where, fall) / np.bincount(where)
    draws = np.concatenate([fall[rng.integers(len(fall), size=(1000, len(fall)))].mean(axis=1)
                            for _ in range(DRAWS // 1000)])
    low, high = np.quantile(draws, [0.025, 0.975])
    return {"gain": float(fall.mean()), "low": float(low), "high": float(high)}


def verdict(result):
    if result["low"] > THRESHOLD:
        return "useful"
    if result["high"] < THRESHOLD:
        return "not useful"
    return "undecided"


def compare(data, train, test, outcome, name, rng):
    y = 100 * data[outcome]
    fit = lambda x: errors(x[train], y[train], x[test], y[test], name)
    e = {"B0": np.abs(y[test] - y[train].mean())}
    for label, columns in (("B1", B1), ("B2", B2), ("B3", B3), ("K0 only", K0_MEASURES)):
        e[label] = fit(table(data, columns))
    # Placebo: the same K-theory columns, each network receiving those of another one.
    shuffled = np.empty((len(y), len(K0_MEASURES)))
    for part in (train, test):
        shuffled[part] = table(data, K0_MEASURES)[rng.permutation(part)]
    e["placebo"] = fit(np.column_stack([table(data, B2), shuffled]))
    result = {"mae": {k: float(v.mean()) for k, v in e.items()},
              "B2 to B3": gain(e["B2"], e["B3"], rng),
              "B2 to placebo": gain(e["B2"], e["placebo"], rng),
              "B1 to B2": gain(e["B1"], e["B2"], rng)}
    result["verdict"] = verdict(result["B2 to B3"])
    return result


def sensitivity(data, train, test, name, rng):
    """Would the test see a real effect? Add a known one, carried by K0 only."""
    y = 100 * data[PRIMARY]
    signal = np.where(data["k0_rank_3"] > 0, 1.0, -1.0)
    out = {}
    for size in (0, 2, 5):
        moved = np.clip(y + size * signal, 0, 100)
        e = [errors(table(data, c)[train], moved[train], table(data, c)[test], moved[test], name)
             for c in (B2, B3)]
        out[str(size)] = gain(*e, rng)
    return out


def single_runs(data, runs, train, test, name, rng):
    """Second question: one run, seen up to step 2."""
    place = {g: i for i, g in enumerate(data["graph"])}
    row = np.array([place[g] for g in runs["graph"]])
    y, early = 100 * runs["outside"], table(runs, EARLY)
    inside, held = np.isin(row, train), np.isin(row, test)
    e = {"B0": np.abs(y[held] - np.median(y[inside]))}
    for label, columns in (("B1", B1), ("B2", B2), ("B3", B3)):
        x = np.column_stack([early, table(data, columns)[row]])
        e[label] = errors(x[inside], y[inside], x[held], y[held], name)
    result = {"mae": {k: float(v.mean()) for k, v in e.items()},
              "B2 to B3": gain(e["B2"], e["B3"], rng, row[held])}
    result["verdict"] = verdict(result["B2 to B3"])
    return result


def rounded(value):
    """Six decimals: the last bits depend on the number of threads."""
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    return round(value, 6) if isinstance(value, float) else value


def pilot(data):
    keep = np.flatnonzero(data["family"] == "lattice")
    for name in ("ridge", "boosting", "trees"):
        for label, columns in (("B1", B1), ("B2", B2)):
            x, y = table(data, columns)[keep], 100 * data[PRIMARY][keep]
            e = [errors(x[a], y[a], x[b], y[b], name).mean()
                 for a, b in KFold(5, shuffle=True, random_state=0).split(x)]
            print(f"{name:9} {label}  mean absolute error {np.mean(e):.2f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    data = load(args.folder / "graphs.csv.gz")
    if args.pilot:
        return pilot(data)
    plan = json.loads(Path(__file__).with_name("exp1_plan.json").read_text())
    name, rng = plan["learner"], np.random.default_rng(plan["analysis_seed"])
    lattice = np.flatnonzero(data["family"] == "lattice")
    train, test = lattice[:plan["train"]], lattice[plan["train"]:]
    result = {"learner": name, "train": len(train), "test": len(test), "threshold": THRESHOLD,
              "same family": {o: compare(data, train, test, o, name, rng) for o in OUTCOMES}}
    result["other families"] = {
        f: compare(data, train, np.flatnonzero(data["family"] == f), PRIMARY, name, rng)
        for f in ("random", "unequal", "degrees")}
    result["single runs"] = single_runs(data, load(args.folder / "runs.csv.gz"),
                                        train, test, name, rng)
    result["sensitivity"] = sensitivity(data, train, test, name, rng)
    result["other learners"] = {
        other: compare(data, train, test, PRIMARY, other, rng)
        for other in ("ridge", "boosting", "trees") if other != name}
    result["k0"] = {
        "largest difference between log order and log pdet":
            float(np.abs(data["k0_log_order"] - data["log_pdet"]).max()),
        "networks with free rank above 0": int((data["k0_free_rank"] > 0).sum()),
        "share cyclic at odd primes 3 and 7":
            float(((data["k0_rank_3"] <= 1) & (data["k0_rank_7"] <= 1)).mean()),
        "correlation of log exponent and log order":
            float(np.corrcoef(data["k0_log_exponent"], data["k0_log_order"])[0, 1])}
    result = rounded(result)
    (args.folder / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
