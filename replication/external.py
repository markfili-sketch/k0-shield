"""Second program for EXP-11 to EXP-13. It shares no code with experiments/external_run.py.

python -m replication.external build/external results

EXP-11: the labels of people are counted again. The labels of the filter are not, because the filter is the object
of the test. EXP-12: another way to find near copies. EXP-13: another way to group the stores and to vote.
"""

import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from html import unescape
from math import ceil
from pathlib import Path


def same(name, mine, theirs):
    if abs(mine - theirs) > 6e-5:
        raise SystemExit(f"{name}: {mine} here, {theirs} in the results")
    print(f"ok  {name}: {mine:g}")


def saved(results, number):
    return json.loads((results / f"exp{number}-main/analysis.json").read_text())


def replies(data, results):
    root, want = data / "rumoureval", saved(results, 11)
    labels = {}
    for path in [root / "test_label.json", *(root / "semeval2017-task8-dataset/traindev").glob("*subtaskA*.json")]:
        labels.update(json.loads(path.read_text()))
    from hashlib import sha256
    found, threads = Counter(), 0
    for folder in {p.parent for p in root.glob("semeval*/**/structure.json")}:
        if int(sha256(folder.name.encode()).hexdigest(), 16) % 10 == 0:
            continue
        threads += 1
        found.update(labels[p.stem] for p in (folder / "replies").glob("[0-9]*.json") if p.stem in labels)
    same("discussions", threads, want["threads"])
    for label, count in want["all threads"]["labels by people"].items():
        same(f"replies labelled {label}", found[label], count)


def skeleton(text):
    text = unicodedata.normalize("NFKC", unescape(text)).lower()
    text = re.sub(r"@[\w-]+", " ", re.sub(r"https?://[\w./?=&%-]+", " ", text))
    return "".join(c for c in text if c.isalnum())


def posts(data, results, level=0.6):
    want, seen = saved(results, 12), set()
    with open(data / "weibo/rumors_v170613.json", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                p = json.loads(line)
                if "//@" not in p["rumorText"] and len(s := skeleton(p["rumorText"])) >= 20:
                    seen.add((s, p["rumormongerUrl"]))
    accounts = defaultdict(set)
    for text, who in seen:
        accounts[text].add(who)
    texts = sorted(accounts)
    same("identical texts", len(texts), want["identical text"]["different texts"])
    same("false origins, identical text", 1 - len(texts) / len(seen),
         want["identical text"]["false origins, share of recorded origins"])
    # Two sets with similarity >= level must share one of their rarest pieces.
    cut = [{t[i:i + 5] for i in range(len(t) - 4)} for t in texts]
    common = Counter(p for c in cut for p in c)
    order = sorted(range(len(texts)), key=lambda i: (len(cut[i]), i))
    shelf, group, leader_shelf, leaders = defaultdict(list), list(range(len(texts))), defaultdict(list), 0

    def top(i):
        while group[i] != i:
            i = group[i]
        return i

    owner = {}
    for i in order:
        pieces, size = cut[i], len(cut[i])
        rare = sorted(pieces, key=lambda p: (common[p], p))[:size - ceil(level * size) + 1]
        for j in {j for p in rare for j in shelf[p]}:
            if len(cut[j]) >= level * size and top(i) != top(j):
                shared = len(pieces & cut[j])
                if shared >= level * (size + len(cut[j]) - shared):
                    group[top(i)] = top(j)
        # Stricter, chosen after the freeze: similar to the first text of the group itself, so no chains.
        best = None
        for j in {j for p in rare for j in leader_shelf[p]}:
            shared = len(pieces & cut[j])
            if shared >= level * (size + len(cut[j]) - shared):
                best = j
                break
        owner[i] = i if best is None else best
        for p in rare:
            shelf[p].append(i)
            if best is None:
                leader_shelf[p].append(i)
    for name, root in (("chains allowed", top), ("no chains", owner.get)):
        members = defaultdict(set)
        for i, t in enumerate(texts):
            members[root(i)] |= accounts[t]
        recorded = sum(map(len, members.values()))
        share = 1 - len(members) / recorded
        if name == "chains allowed":
            same("groups at 0.6", len(members), want["similarity 0.6"]["different texts"])
            same("false origins at 0.6", share, want["similarity 0.6"]["false origins, share of recorded origins"])
        else:
            print(f"    {name}: {len(members)} groups, false origins {share:.4f}, "
                  f"largest {max(map(len, members.values()))}")


def words(text):
    skip = set("by and author authors joint editor editors ed eds jr sr phd dr with et al not available none "
               "unknown the illustrator".split())
    text = unicodedata.normalize("NFKD", unescape(text)).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"([a-z])['-](?=[a-z])", r"\1", text)
    return " ".join(sorted({w for w in re.split(r"[^a-z]+", text) if len(w) > 1} - skip))


def thirteen(code):
    code = code.strip()
    if len(code) == 13:
        return code
    digits = [9, 7, 8, *map(int, code[:9])]
    return "".join(map(str, digits)) + str((10 - (sum(digits[::2]) + 3 * sum(digits[1::2])) % 10) % 10)


def stores(data, results):
    want = saved(results, 13)["10 books in common, 0.8 the same"]["test books"]
    offers = {}
    with open(data / "books/book.txt", encoding="utf-8", errors="replace") as file:
        for line in file:
            cell = line.rstrip("\n").split("\t")
            if len(cell) == 4 and words(cell[3]):
                offers.setdefault((cell[0].strip(), thirteen(cell[1])),
                                  (" ".join(cell[2].split()), " ".join(cell[3].split()), words(cell[3])))
    shelves = defaultdict(dict)
    for (store, book), offer in offers.items():
        shelves[store][book] = offer
    big = sorted(s for s in shelves if len(shelves[s]) >= 10)
    near = defaultdict(set)
    for i, a in enumerate(big):
        for b in big[:i]:
            both = shelves[a].keys() & shelves[b].keys()
            if len(both) >= 10 and sum(shelves[a][k][:2] == shelves[b][k][:2] for k in both) >= .8 * len(both):
                near[a].add(b)
                near[b].add(a)
    origin = {}
    for s in shelves:
        stack = [s]
        while stack:
            t = stack.pop()
            if t not in origin:
                origin[t] = s
                stack += near[t]
    right = {"counting voices (N)": 0, "counting origins (U)": 0}
    count = 0
    for line in (data / "books/book_golden.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        cell = line.split("\t")
        if len(cell) < 2 or not words(cell[1]):
            continue
        count += 1
        book, truth = thirteen(cell[0]), words(cell[1])
        for name, who in (("counting voices (N)", lambda s: s), ("counting origins (U)", origin.get)):
            votes = Counter(v for v, _ in {(shelves[s][book][2], who(s)) for s in shelves if book in shelves[s]})
            best = [v for v, n in votes.items() if n == max(votes.values())]
            right[name] += best.count(truth) / len(best)
    same("test books", count, want["books"])
    for name, total in right.items():
        same(name, total / count, want[name])


if __name__ == "__main__":
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    replies(folder, out)
    posts(folder, out)
    stores(folder, out)
