"""Second program for EXP-16, without the code of src/k0shield/copies.py.

python -m replication.news build/external results/exp16-main
"""

import json
import sys
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

from replication.copies import pieces

want = json.loads((Path(sys.argv[2]) / "analysis.json").read_text())
names = ["wholly derived", "partially derived", "not derived"]
total, near, whole = Counter(), Counter(), Counter()
for row in pq.read_table(Path(sys.argv[1]) / "counter.parquet").to_pylist():
    label = names[row["derived"]["classification"]]
    a, b = pieces(row["source"]["body"]), pieces(row["derived"]["body"])
    total[label] += 1
    near[label] += len(a & b) >= .6 * min(len(a), len(b))
    whole[label] += len(a & b) >= .6 * len(a | b)
for rule, mine in (("shorter text only (main)", near), ("all pieces (EXP-15)", whole)):
    assert {k: mine[k] for k in names} == want["rules"][rule]["joined"], (rule, mine)
    right = (mine[names[0]] + mine[names[1]] + total[names[2]] - mine[names[2]]) / sum(total.values())
    assert abs(right - want["pairs with the right number of origins"][rule]) < 6e-6
    print(f"ok  {rule}: {dict(mine)} of {dict(total)}, right {right:.4f}")
