"""EXP-11 to EXP-13: K0 Shield on data collected and labelled by other people.

experiments/external_data.sh build/external          downloads fixed versions of the data
python experiments/external_run.py language build/external results/exp11-main
python experiments/external_run.py records  build/external results/exp12-main
python experiments/external_run.py books    build/external results/exp13-main

Add --pilot for the part of the data that was read before the freeze. The rules are frozen in
docs/protocol-external.md. Results hold totals only: no text, no names, no ids of posts.
"""

import argparse
import hashlib
import html
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from common import save_json

SEED = 1100
DRAWS = 5000


def pilot_part(name):
    """One tenth of the items, chosen by a hash of their name."""
    return int(hashlib.sha256(str(name).encode()).hexdigest(), 16) % 10 == 0


class Groups:
    """Connected components."""

    def __init__(self, items):
        self.up = {i: i for i in items}

    def find(self, i):
        while self.up[i] != i:
            self.up[i] = i = self.up[self.up[i]]
        return i

    def join(self, a, b):
        self.up[self.find(a)] = self.find(b)


# EXP-11: the frozen language filter against labels given by people

def tweet_text(text):
    """The words of a tweet, without links and without the names a reply starts with."""
    text = re.sub(r"https?://\S+", " ", html.unescape(text))
    return re.sub(r"\s+", " ", re.sub(r"^(?:\s*\.?@\w+)+", " ", text)).strip()


def tweets(folder):
    base = folder / "rumoureval"
    labels = {}
    for f in ("semeval2017-task8-dataset/traindev/rumoureval-subtaskA-train.json",
              "semeval2017-task8-dataset/traindev/rumoureval-subtaskA-dev.json", "test_label.json"):
        labels |= json.loads((base / f).read_text())
    threads = []
    for source in sorted(base.glob("semeval2017-task8-*/**/source-tweet/*.json")):
        if source.name.startswith("."):
            continue
        first = json.loads(source.read_text())
        event = source.parents[2].name
        replies = [json.loads(p.read_text()) for p in sorted(source.parents[1].glob("replies/*.json"))
                   if not p.name.startswith(".")]
        threads.append({"id": source.stem, "event": event, "claim": tweet_text(first["text"]),
                        "stance": labels.get(source.stem),
                        "replies": [{"text": tweet_text(r["text"]), "label": labels[str(r["id"])]}
                                    for r in replies if str(r["id"]) in labels]})
    return threads


def language(folder, pilot):
    from exp5_run import bound, trained, words_only

    from k0shield.language import load
    threads, rules = tweets(folder), load("en")
    threads = [t for t in threads if pilot_part(t["id"]) == pilot]       # the pilot stays out of the test
    rows = [{"claim_id": t["id"], "source": t["stance"], "label": r["label"], "text": r["text"],
             "rules": rules.label(r["text"], t["claim"]).function if r["text"] else "ambiguity",
             "words": words_only("en", r["text"])} for t in threads for r in t["replies"]]
    for r, label in zip(rows, trained("en", [r["text"] for r in rows])):
        r["trained"] = label
    out = {"threads": len(threads), "threads by label of the first tweet":
           dict(Counter(str(t["stance"]) for t in threads))}
    for name, chosen in (("main", [r for r in rows if r["source"] == "support"]), ("all threads", rows)):
        out[name] = {"replies": len(chosen), "labels by people": dict(Counter(r["label"] for r in chosen))}
        for arm in ("no filter", "words", "trained", "rules"):
            rng = np.random.default_rng(SEED)
            counted = [arm == "no filter" or r[arm] == "endorsement" for r in chosen]
            wrong = [(c, r["claim_id"]) for c, r in zip(counted, chosen) if r["label"] != "support"]
            right = [c for c, r in zip(counted, chosen) if r["label"] == "support"]
            of = lambda label, f: [r[arm] == f for r in chosen if r["label"] == label]
            out[name][arm] = {
                "counted by mistake": sum(c for c, _ in wrong),
                "false origins": np.mean([c for c, _ in wrong]),
                "upper end": bound([c for c, _ in wrong], [i for _, i in wrong], rng),
                "confirmations found": np.mean(right),
                "precision": sum(right) / max(sum(counted), 1),
                "denials counted as confirmations": np.mean(
                    [c for c, r in zip(counted, chosen) if r["label"] == "deny"])}
            if arm != "no filter":
                out[name][arm] |= {"denials found": np.mean(of("deny", "denial")),
                                   "questions found": np.mean(of("query", "question"))}
    # The frozen link between first tweets about the same event.
    linked = tried = 0
    by_event = defaultdict(list)
    for t in threads:
        by_event[t["event"]].append({"id": t["id"], "text": t["claim"]})
    for event, items in by_event.items():
        if len(event) < 30 and event != "semeval2017-task8-test-data":
            tried += len(items)
            linked += sum(rules.link(m, items[:i]) is not None for i, m in enumerate(items))
    out["first tweets linked to an earlier one of the same event"] = {"tweets": tried, "linked": linked}
    main = out["main"]
    out["conditions"] = {
        "false origins below 5%": main["rules"]["upper end"] < 0.05,
        "precision above no filter": main["rules"]["precision"] > main["no filter"]["precision"],
        "finds half of the confirmations": bool(main["rules"]["confirmations found"] >= 0.5)}
    return out


# EXP-12: how good are the records of a real platform?

def plain(text):
    """Letters, digits and Chinese characters only. Links and names of accounts go away."""
    text = unicodedata.normalize("NFKC", html.unescape(text)).lower()
    text = re.sub(r"https?://[\w./?=&%-]+|@[\w-]+", " ", text)
    return re.sub(r"[\W_]+", "", text)


def pieces(text, size=5):
    return {text[i:i + size] for i in range(len(text) - size + 1)}


def near_copies(texts, levels):
    """Pairs of texts with Jaccard similarity of 5-character pieces at or above each level."""
    from scipy.sparse import csr_matrix
    index, rows, cols = {}, [], []
    for i, t in enumerate(texts):
        for p in pieces(t):
            rows.append(i)
            cols.append(index.setdefault(p, len(index)))
    x = csr_matrix((np.ones(len(rows), dtype=np.int32), (rows, cols)), shape=(len(texts), len(index)))
    sizes, found = np.asarray(x.sum(axis=1)).ravel(), []
    for start in range(0, len(texts), 1000):
        shared = (x[start:start + 1000] @ x.T).tocoo()
        i, j = shared.row + start, shared.col
        similar = shared.data / (sizes[i] + sizes[j] - shared.data)
        keep = (i < j) & (similar >= min(levels))
        found += zip(i[keep].tolist(), j[keep].tolist(), similar[keep].tolist())
    return {v: [(i, j) for i, j, s in found if s >= v] for v in levels}


def records(folder, pilot):
    base = folder / "weibo"
    posts = [json.loads(line) for line in (base / "rumors_v170613.json").read_text().splitlines() if line.strip()]
    if pilot:
        posts = [p for p in posts if pilot_part(p["rumorCode"])]
    total = len(posts)
    # Posts that quote a chain show that they are copies, so they do not claim to be origins.
    chained = sum("//@" in p["rumorText"] for p in posts)
    kept = {}
    for p in posts:
        text = plain(p["rumorText"])
        if "//@" not in p["rumorText"] and len(text) >= 20:
            kept[p["rumormongerUrl"], text] = text          # one account, one text: counted once
    keys = sorted(kept)
    accounts, texts = [k[0] for k in keys], [k[1] for k in keys]
    out = {"posts": total, "posts that show a chain": chained, "posts compared": len(keys)}
    exact = Groups(range(len(keys)))
    first = {}
    for i, t in enumerate(texts):
        exact.join(i, first.setdefault(t, i))
    pairs = near_copies(texts, (0.4, 0.6, 0.8))

    def describe(groups):
        members = defaultdict(set)
        for i in range(len(keys)):
            members[groups.find(i)].add(accounts[i])
        sizes = np.array(sorted((len(m) for m in members.values()), reverse=True))
        return {"recorded origins": int(sizes.sum()), "different texts": len(sizes),
                "false origins, share of recorded origins": 1 - len(sizes) / sizes.sum(),
                "texts posted by two or more accounts": int((sizes > 1).sum()),
                "share of posts in groups of 2 or more": sizes[sizes > 1].sum() / sizes.sum(),
                "share of posts in groups of 10 or more": sizes[sizes >= 10].sum() / sizes.sum(),
                "largest groups": sizes[:5]}

    out["identical text"] = describe(exact)
    for level, found in pairs.items():
        groups = Groups(range(len(keys)))
        for i, j in found:
            groups.join(i, j)
        out[f"similarity {level}"] = describe(groups)

    # Repost trees. The publishers removed the quoted chains and every repost whose parent is gone,
    # so lost links cannot be measured here. What remains: how many copies carry no words at all.
    names = [f for kind in ("rumor-repost", "non-rumor-repost")
             for f in sorted((base / "CED_Dataset" / kind).glob("*.json"))]
    if pilot:
        names = [f for f in names if pilot_part(f.name)]
    count, sizes = Counter(), []
    for f in names:
        tree = json.loads(f.read_text())
        known = {r["mid"] for r in tree}
        sizes.append(len(tree))
        for r in tree:
            count["reposts"] += 1
            count["copies of a copy"] += r["parent"] != ""
            count["parent outside the data"] += r["parent"] not in known | {""}
            count["without words"] += r["text"].strip() in ("", "转发微博", "Repost")
    out["repost trees"] = {"trees": len(names), "median reposts of one post": np.median(sizes)} | dict(count) | {
        "share without words": count["without words"] / count["reposts"]}
    main = out["similarity 0.6"]["false origins, share of recorded origins"]
    out["predictions"] = {"at least 10% false origins": bool(main >= 0.10),
                          "at least 5% with identical text only":
                              bool(out["identical text"]["false origins, share of recorded origins"] >= 0.05)}
    return out


# EXP-13: does counting origins find the truth more often than counting voices?

NOISE = {"by", "and", "author", "authors", "joint", "editor", "editors", "ed", "eds", "jr", "sr", "phd",
         "dr", "with", "et", "al", "not", "available", "none", "unknown", "the", "illustrator"}


def names_in(text):
    """An author list as a set of names without initials, so that order and commas do not matter."""
    text = unicodedata.normalize("NFKD", html.unescape(text)).encode("ascii", "ignore").decode().lower()
    words = re.findall(r"[a-z]+", re.sub(r"(?<=[a-z])['\-](?=[a-z])", "", text))
    return frozenset(w for w in words if len(w) > 1 and w not in NOISE)


def isbn13(code):
    code = code.strip()
    if len(code) != 10:
        return code
    body = "978" + code[:9]
    return body + str(-sum(int(d) * (1 + 2 * (i % 2)) for i, d in enumerate(body)) % 10)


def books(folder):
    base = folder / "books"
    listed = defaultdict(dict)          # book -> store -> (raw words, set of names)
    for line in (base / "book.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        cells = line.split("\t")
        if len(cells) == 4 and names_in(cells[3]):
            raw = " ".join((cells[2] + " | " + cells[3]).split())
            listed[isbn13(cells[1])].setdefault(cells[0].strip(), (raw, names_in(cells[3])))
    truth = {}
    for part in ("golden", "silver"):
        truth[part] = {}
        for line in (base / f"book_{part}.txt").read_text(encoding="utf-8", errors="replace").splitlines():
            cells = line.split("\t")
            if len(cells) > 1 and names_in(cells[1]):
                truth[part][isbn13(cells[0])] = names_in(cells[1])
    return listed, truth


def same_catalogue(listed, least, share):
    """Stores that write title and authors in exactly the same way, book after book."""
    both, same, stores = Counter(), Counter(), set()
    for rows in listed.values():
        names = sorted(rows)
        stores.update(names)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                both[a, b] += 1
                same[a, b] += rows[a][0] == rows[b][0]
    groups = Groups(sorted(stores))
    for (a, b), n in both.items():
        if n >= least and same[a, b] >= share * n:
            groups.join(a, b)
    return {s: groups.find(s) for s in stores}


def choose(rows, truth, origin):
    """Chance that the author list with most votes is right. Ties are drawn, so they count in part."""
    votes = defaultdict(set)
    for store, (_, names) in rows.items():
        votes[names].add(origin[store])
    top = max(map(len, votes.values()))
    winners = [v for v, who in votes.items() if len(who) == top]
    return (truth in winners) / len(winners)


def compare(listed, truth, origin, rng):
    ids = sorted(b for b in truth if b in listed)
    alone = {s: s for s in origin}
    n = np.array([choose(listed[b], truth[b], alone) for b in ids])
    u = np.array([choose(listed[b], truth[b], origin) for b in ids])
    one = np.array([np.mean([names == truth[b] for _, names in listed[b].values()]) for b in ids])
    # Placebo: groups of the same sizes, with the stores put in at random.
    stores, placebo = sorted(origin), []
    for _ in range(200):
        mixed = dict(zip(stores, [origin[stores[i]] for i in rng.permutation(len(stores))]))
        placebo.append(np.mean([choose(listed[b], truth[b], mixed) for b in ids]))
    gain = u - n
    draws = gain[rng.integers(len(ids), size=(DRAWS, len(ids)))].mean(axis=1)
    return {"books": len(ids), "one store at random": one.mean(), "counting voices (N)": n.mean(),
            "counting origins (U)": u.mean(), "gain": gain.mean(),
            "gain_low": np.quantile(draws, .025), "gain_high": np.quantile(draws, .975),
            "books better": int((gain > 0).sum()), "books worse": int((gain < 0).sum()),
            "placebo, mean": np.mean(placebo), "placebo, 95% below": np.quantile(placebo, .95),
            "some store is right": np.mean([any(v == truth[b] for _, v in listed[b].values()) for b in ids])}


LINK = (10, 0.8)       # books in common, share written in the same way


def bookstores(folder, pilot):
    listed, truth = books(folder)
    held = truth["golden"]
    learn = {b: v for b, v in truth["silver"].items() if b not in held}
    out = {"books listed": len(listed), "stores": len({s for r in listed.values() for s in r})}
    for least, share in [(5, .3), (5, .5), (5, .8), (10, .3), (10, .5), (10, .8), (20, .5)]:
        # The books of the test never help to choose the rule. They do help to find the groups.
        origin = same_catalogue(listed if not pilot else {b: r for b, r in listed.items() if b not in held},
                                least, share)
        sizes = Counter(origin.values())
        row = {"groups of two or more": sum(v > 1 for v in sizes.values()),
               "stores in them": sum(v for v in sizes.values() if v > 1), "largest": max(sizes.values()),
               "development books": compare(listed, learn, origin, np.random.default_rng(SEED))}
        if not pilot:
            row["test books"] = compare(listed, held, origin, np.random.default_rng(SEED))
        out[f"{least} books in common, {share} the same"] = row
    if not pilot:
        test = out["{} books in common, {} the same".format(*LINK)]["test books"]
        out["conditions"] = {"origins beat voices": bool(test["gain_low"] > 0),
                             "origins beat the placebo": bool(test["counting origins (U)"] > test["placebo, 95% below"])}
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=("language", "records", "books"))
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run = {"language": language, "records": records, "books": bookstores}[args.part]
    result = run(args.data, args.pilot)
    args.out.mkdir(parents=True, exist_ok=True)
    save_json(args.out / "analysis.json", {"pilot": args.pilot} | result)
    print((args.out / "analysis.json").read_text())


if __name__ == "__main__":
    main()
