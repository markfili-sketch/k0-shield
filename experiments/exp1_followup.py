"""EXP-1, exploratory follow-up, written after seeing the results. Not part of the protocol.

In the family with unequal degrees B3 gained half a point. Is that K-theory? We compare
B2 plus columns that hold no K-theory (a second copy of log_pdet) with B2 plus single K0 columns.

python experiments/exp1_followup.py results/exp1-main
"""

import json
import sys
from pathlib import Path

import numpy as np

from exp1_analyze import K0_MEASURES, PRIMARY, errors, gain, learner, load, rounded, table
from k0shield.measures import B2



def main():
    folder = Path(sys.argv[1])
    data, rng = load(folder / "graphs.csv.gz"), np.random.default_rng(1)
    y, base = 100 * data[PRIMARY], table(data, B2)
    train = np.flatnonzero(data["family"] == "lattice")[:3000]
    shape = [c for c in K0_MEASURES if c not in ("k0_log_order", "k0_log_exponent")]
    extra = {"copy of log_pdet": ["log_pdet"], "k0_log_order": ["k0_log_order"],
             "k0_log_exponent": ["k0_log_exponent"], "shape only": shape}
    out = {}
    for family in ("random", "unequal", "degrees"):
        test = np.flatnonzero(data["family"] == family)
        before = errors(base[train], y[train], base[test], y[test], "boosting")
        out[family] = {}
        for name, columns in extra.items():
            x = np.column_stack([base, table(data, columns)])
            out[family][name] = gain(before, errors(x[train], y[train], x[test], y[test],
                                                    "boosting"), rng)
        # Same learned model, but each test network gets the largest factor of another one.
        column = data["k0_log_exponent"][:, None]
        x, swapped = np.column_stack([base, column]), column.copy()
        swapped[test] = column[rng.permutation(test)]
        after = errors(x[train], y[train], np.column_stack([base, swapped])[test], y[test], "boosting")
        out[family]["k0_log_exponent of another network"] = gain(before, after, rng)
        out[family]["mean log exponent"] = float(column[test].mean())
        out[family]["bias of B2"] = float((learner("boosting").fit(base[train], y[train])
                                           .predict(base[test]) - y[test]).mean())
    (folder / "followup.json").write_text(json.dumps(rounded(out), indent=2) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
