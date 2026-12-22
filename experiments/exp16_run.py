"""EXP-16: the rival rule of EXP-15 on real newspaper stories, once.

python experiments/exp16_run.py build/external results/exp16-main

COUNTER: 600 pairs of an agency story and a newspaper story in Urdu, labelled by people as wholly derived,
partially derived or not derived. Needs pyarrow. Protocol: docs/protocol-exp16.md.
"""

import argparse
from pathlib import Path

import numpy as np
from common import save_json
from scipy.stats import beta

from k0shield.copies import Copies

LABELS = ("wholly derived", "partially derived", "not derived")
RULES = {"shorter text only (main)": {"whole": False}, "all pieces (EXP-15)": {}}
DRAWS = 10000


def pairs(folder):
    import pyarrow.parquet as pq
    rows = pq.read_table(folder / "counter.parquet").to_pylist()
    return [(r["source"]["body"], r["derived"]["body"], LABELS[r["derived"]["classification"]]) for r in rows]


def joins(first, second, rule):
    copies = Copies(**rule)
    copies.find("agency", first)
    return copies.find("newspaper", second) is not None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    rows, rng = pairs(args.data), np.random.default_rng(1600)
    label = np.array([r[2] for r in rows])
    copied = label != "not derived"
    # A derived story has one origin behind the pair, an independent one two.
    right = {"never join": ~copied, "always join": copied}
    out = {"pairs": len(rows), "labels": {k: int((label == k).sum()) for k in LABELS}, "rules": {}}
    for name, rule in RULES.items():
        joined = np.array([joins(a, b, rule) for a, b, _ in rows])
        right[name] = joined == copied
        wrong, alone = int(joined[~copied].sum()), int((~copied).sum())
        out["rules"][name] = {
            "joined": {k: int(joined[label == k].sum()) for k in LABELS},
            "independent joined, share": wrong / alone,
            "independent joined, upper end": float(beta.ppf(.975, wrong + 1, alone - wrong)) if wrong < alone else 1.0,
            "copies found, share": joined[copied].mean()}
    out["pairs with the right number of origins"] = {k: v.mean() for k, v in right.items()}
    main_ = "shorter text only (main)"
    pick = rng.integers(len(rows), size=(DRAWS, len(rows)))
    out["gain of the rule"] = {}
    for other in ("never join", "always join", "all pieces (EXP-15)"):
        gain = right[main_].astype(float) - right[other]
        draws = gain[pick].mean(axis=1)
        out["gain of the rule"][other] = {"mean": gain.mean(), "low": np.quantile(draws, .025), "high": np.quantile(draws, .975)}
    rule = out["rules"][main_]
    out["conditions"] = {
        "independent stories joined below 10%": rule["independent joined, upper end"] < .1,
        "at least half of the copies found": bool(rule["copies found, share"] >= .5),
        "better than never and always joining": all(
            bool(out["gain of the rule"][k]["low"] > 0) for k in ("never join", "always join"))}
    args.out.mkdir(parents=True, exist_ok=True)
    save_json(args.out / "analysis.json", out)
    print((args.out / "analysis.json").read_text())


if __name__ == "__main__":
    main()
