"""EXP-9 (Gate 2), analysis: the rule of EXP-1 on directed and on uneven networks.

python experiments/exp9_analyze.py build/exp9            the frozen analysis
python experiments/exp9_analyze.py build/exp9 --pilot    compare learners with B1 and B2 only
"""

import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
from common import save_json
from exp1_analyze import errors, gain, table, verdict

from k0shield import directed, measures

OUTCOMES = ("cascade_k2s3", "cascade_k2s5", "cascade_k3s10", "cascade_mixed")
PRIMARY = "cascade_k2s3"
TRAIN = 3000
LEARNER = {"directed": "trees", "uneven": "trees"}      # chosen in the pilot without B3
SETS = {"directed": (directed.D1, directed.D2, directed.K_MEASURES),
        "uneven": (measures.B1, measures.B2, measures.K0_MEASURES)}
SIZE = {"directed": ("k0_free_rank", "k1_rank", "k0_log_order"),
        "uneven": ("k0_free_rank", "k0_log_order")}


def load(path):
    with gzip.open(path, "rt") as file:
        rows = [r for r in csv.DictReader(file) if not r.get("error")]
    text = ("family", "regime", "error")
    return {c: np.array([r[c] if c in text else float(r[c] or "nan") for r in rows])
            for c in rows[0] if c != "error"}


def compare(data, sets, train, test, y, name, rng, full=False):
    b1, b2, k = sets
    fit = lambda x: errors(x[train], y[train], x[test], y[test], name)
    e = {"B0": np.abs(y[test] - y[train].mean()), "B2": fit(table(data, b2)),
         "B3": fit(table(data, b2 + k))}
    if full:
        e["B1"], e["K only"] = fit(table(data, b1)), fit(table(data, k))
        shuffled = np.empty((len(y), len(k)))
        for part in (train, test):
            shuffled[part] = table(data, k)[rng.permutation(part)]
        e["placebo"] = fit(np.column_stack([table(data, b2), shuffled]))
    result = {"mae": {n: v.mean() for n, v in e.items()}, "B2 to B3": gain(e["B2"], e["B3"], rng)}
    if full:
        result["B2 to placebo"] = gain(e["B2"], e["placebo"], rng)
    return result | {"verdict": verdict(result["B2 to B3"])}


def analyze(data, regime, rng):
    sets, name = SETS[regime], LEARNER[regime]
    main = np.flatnonzero(data["family"] == "main")
    train, test = main[:TRAIN], main[TRAIN:]
    out = {"learner": name, "train": len(train), "test": len(test)}
    out["same family"] = {o: compare(data, sets, train, test, data[o], name, rng, True)
                          for o in OUTCOMES}
    y = data[PRIMARY]
    out["other families"] = {
        f: compare(data, sets, train, np.flatnonzero(data["family"] == f), y, name, rng, True)
        for f in sorted(set(data["family"]) - {"main"})}
    first = out["same family"][PRIMARY]
    agree = all(v["B2 to B3"]["gain"] > 0 for v in out["other families"].values())
    out["GATE"] = "useful" if first["verdict"] == "useful" and agree else (
        "undecided" if first["verdict"] == "useful" else first["verdict"])
    out["other learners"] = {n: compare(data, sets, train, test, y, n, rng)
                             for n in ("trees", "boosting", "ridge") if n != name}
    # Size of the group first, then its shape, so that a gain can be attributed.
    b1, b2, k = sets
    shape = tuple(c for c in k if c not in SIZE[regime])
    out["shape beyond size"] = compare(data, (b1, b2 + SIZE[regime], shape), train, test, y, name, rng)
    # Two instrument checks: the parity rule, where K-theory must count (THM-22), and an added
    # effect of known size, up or down by whether 3 divides the torsion.
    out["parity rule"] = compare(data, sets, train, test, data["parity"], name, rng, True)
    sign = np.where(data["k0_rank_3"] > 0, 1.0, -1.0)
    out["added effect"] = {
        points: compare(data, sets, train, test, np.clip(y + points * sign, 0, 100), name, rng)
        for points in (0, 2, 5)}
    out["K-theory"] = {
        "free rank above 0": (data["k0_free_rank"] > 0).sum(),
        "more than one factor": (data["k0_factors"] > 1).sum(),
        "divisible by 3": (data["k0_rank_3"] > 0).mean(),
        "R2 of the classic measures for the rank at 2": r2(data, b2, "k0_rank_2", train, test)}
    return out


def r2(data, columns, target, train, test):
    from exp1_analyze import learner
    x, y = table(data, columns), data[target]
    p = learner("boosting").fit(x[train], y[train]).predict(x[test])
    return 1 - ((y[test] - p) ** 2).mean() / y[test].var()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    report = {}
    for number, regime in enumerate(SETS):
        data = load(args.folder / f"{regime}.csv.gz")
        if args.pilot:
            main_family = np.flatnonzero(data["family"] == "main")
            cut = 2 * len(main_family) // 3
            train, test = main_family[:cut], main_family[cut:]
            report[regime] = {
                n: {label: errors(table(data, c)[train], data[PRIMARY][train], table(data, c)[test],
                                  data[PRIMARY][test], n).mean()
                    for label, c in zip(("B1", "B2"), SETS[regime])}
                for n in ("trees", "boosting", "ridge")}
        else:
            report[regime] = analyze(data, regime, np.random.default_rng([9, number]))
    save_json(args.folder / ("learners.json" if args.pilot else "analysis.json"), report)
    print((args.folder / ("learners.json" if args.pilot else "analysis.json")).read_text())


if __name__ == "__main__":
    main()
