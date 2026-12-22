"""Second program for EXP-15, without the code of src/k0shield/copies.py.

python -m replication.copies build/external results/exp15-main
"""

import json
import random
import sys
import unicodedata
from collections import defaultdict
from html import unescape
from pathlib import Path


def pieces(text):
    words = [w for w in unicodedata.normalize("NFKC", unescape(text)).lower().split() if "://" not in w and "@" not in w]
    letters = "".join(c for w in words for c in w if c.isalnum())
    return frozenset(letters[i:i + 5] for i in range(len(letters) - 4)) if len(letters) >= 20 else frozenset()


def main(data, results):
    want = json.loads((results / "analysis.json").read_text())
    tasks = defaultdict(list)
    for line in (data / "answers/data/file_information.csv").read_text().splitlines()[1:]:
        name, task, way = line.split(",")
        text = (data / "answers/data" / name).read_text(encoding="utf-8", errors="replace")
        tasks[task].append((way, pieces(text)))
    names = {"cut": "copied", "light": "changed a little", "heavy": "rewritten", "non": "independent"}
    for rule, share in (("joined (main)", lambda a, b: len(a & b) / len(a | b)),
                        ("shorter text only", lambda a, b: len(a & b) / min(len(a), len(b)))):
        joined = defaultdict(int)
        for task, rows in sorted(tasks.items()):
            near = [[share(a, b) for _, b in rows] for _, a in rows]
            for i, (way, _) in enumerate(rows):
                joined[way] += any(v >= .6 for j, v in enumerate(near[i]) if j != i)
            source = next(i for i, (way, _) in enumerate(rows) if way == "orig")
            total, runs = 0, 400
            for run in range(runs):
                order = [i for i in range(len(rows)) if i != source]
                random.Random(run).shuffle(order)
                order.insert(0, source)
                # A post joins an earlier one whenever one is near enough, so the rest are the origins.
                total += sum(all(near[i][j] < .6 for j in order[:k]) for k, i in enumerate(order))
            gap = abs(total / runs - want[rule]["U by task"][task])
            assert gap < .2, (rule, task, total / runs, want[rule]["U by task"][task])
        for way, name in names.items():
            assert joined[way] == want[rule]["joined"][name][0], (rule, way, joined[way])
        print(f"ok  {rule}: {dict(joined)}, U agrees in {len(tasks)} questions")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
