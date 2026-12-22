"""EXP-15: does joining equal texts repair the count of origins?

python experiments/exp15_run.py build/external results/exp15-main

Texts by people who were told to copy, to rewrite or to answer on their own, so we know the true origins.
Rule: src/k0shield/copies.py. Protocol: docs/protocol-exp15.md.
"""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from common import save_json
from scipy.stats import beta

from k0shield.copies import Copies
from k0shield.ingest import ingest
from k0shield.provenance import Stream, parse

ORDERS = 200
WAYS = {"cut": "copied", "light": "changed a little", "heavy": "rewritten", "non": "independent"}
RULES = {"joined (main)": {}, "shorter text only": {"whole": False}}


def answers(folder):
    base = folder / "answers/data"
    with open(base / "file_information.csv", encoding="utf-8") as file:
        return [{"id": r["File"], "task": r["Task"], "way": r["Category"],
                 "text": (base / r["File"]).read_text(encoding="utf-8", errors="replace")}
                for r in csv.DictReader(file)]


def similar(rows, **rule):
    """For each text: is any other text of the same task a copy by this rule? The order does not matter."""
    found = {r["id"]: False for r in rows}
    for r in rows:
        for other in rows:
            if r is not other and r["task"] == other["task"]:
                c = Copies(**rule)
                c.find("other", other["text"])
                found[r["id"]] |= c.find("this", r["text"]) is not None
    return found


def origins(order, rule):
    """U when every post is recorded as an origin. The source text comes first."""
    posts = [{"id": r["id"], "time": i, "group": "A", "parent": None, "text": r["text"]} for i, r in enumerate(order)]
    if rule == {}:                              # the tool itself
        events = ingest({"version": 1, "domain": "information", "claim": "", "groups": ["A", "B"],
                         "windows": [[0, len(posts)]], "messages": posts}, join_copies=True)["events"]
    else:
        copies, events = Copies(**rule), []
        for p in posts:
            link = copies.find(p["id"], p.pop("text"))
            events.append(p | ({"parent": link[0], "score": link[1]} if link else {}))
    return Stream(parse(events), ["A", "B"]).measure(0, len(posts))["U"].value


def tweets_apart(folder):
    """First tweets about different stories cannot be copies of each other."""
    base = folder / "pheme/raw/pheme-rumour-scheme-dataset/threads/en"
    rows = []
    for path in sorted(base.glob("*/*/annotation.json")):
        story = (path.parts[-3], json.loads(path.read_text()).get("category"))
        for tweet in sorted(path.parent.glob("source-tweets/[0-9]*.json")):
            rows.append((story, tweet.stem, json.loads(tweet.read_text())["text"]))
    story_of, copies = {name: s for s, name, _ in rows}, Copies()
    links = [(s, copies.find(name, text)) for s, name, text in rows]
    links = [(s, story_of[link[0]]) for s, link in links if link]
    return {"first tweets": len(rows), "joined within a story": sum(a == b for a, b in links),
            "joined across stories": sum(a != b for a, b in links)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    rows, rng = answers(args.data), np.random.default_rng(1500)
    tasks = sorted({r["task"] for r in rows})
    truth = {t: 1 + sum(r["way"] == "non" for r in rows if r["task"] == t) for t in tasks}
    out = {"texts": len(rows), "true origins": truth}
    for name, rule in RULES.items():
        found = similar(rows, **rule)
        result = {"joined": {label: [sum(found[r["id"]] for r in rows if r["way"] == way),
                                     sum(r["way"] == way for r in rows)] for way, label in WAYS.items()}}
        wrong, alone = result["joined"]["independent"]
        result["independent joined, upper end"] = float(beta.ppf(.975, wrong + 1, alone - wrong)) if wrong < alone else 1.0
        result["copies found"] = sum(result["joined"][k][0] for k in list(WAYS.values())[:3])
        result["U by task"], result["error by task"] = {}, {}
        for t in tasks:
            here = [r for r in rows if r["task"] == t]
            first, rest = [r for r in here if r["way"] == "orig"], [r for r in here if r["way"] != "orig"]
            values = np.array([origins(first + [rest[i] for i in rng.permutation(len(rest))], rule)
                               for _ in range(ORDERS)])
            result["U by task"][t] = values.mean()
            result["error by task"][t] = np.abs(values - truth[t]).mean()
        out[name] = result
    out["no joining, error by task"] = {t: sum(r["task"] == t for r in rows) - truth[t] for t in tasks}
    out["tweets"] = tweets_apart(args.data)
    main_, before = out["joined (main)"], out["no joining, error by task"]
    out["conditions"] = {
        "at most 1 of 38 independent answers joined": main_["joined"]["independent"][0] <= 1,
        "smaller error of U in all five tasks": all(bool(main_["error by task"][t] < before[t]) for t in tasks),
        "at least half of the copies found": main_["copies found"] >= 29}
    args.out.mkdir(parents=True, exist_ok=True)
    save_json(args.out / "analysis.json", out)
    print((args.out / "analysis.json").read_text())


if __name__ == "__main__":
    main()
