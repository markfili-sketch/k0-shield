"""EXP-14: did the people who confirmed a story have evidence of their own?

python experiments/exp14_run.py build/external results/exp14-main

Complete PHEME data. Add --pilot for the German discussions. Rules: docs/protocol-exp14.md.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
from common import save_json

OWN = {"witnessed", "picture-attached"}
POINTS = {"url-given", "source-quoted"}
SHORT = {"t.co", "bit.ly", "ow.ly", "goo.gl", "tinyurl.com", "dlvr.it", "buff.ly", "is.gd", "ift.tt", "trib.al", "fb.me"}
DRAWS = 5000


def kinds(label):
    return {k.strip() for k in str(label.get("evidentiality", "")).split(",")}


def site(tweet):
    """The site of the first link that is not a shortener or Twitter itself."""
    for u in tweet.get("entities", {}).get("urls", []):
        host = (urlsplit(u.get("expanded_url") or "").hostname or "").removeprefix("www.")
        if host and host not in SHORT | {"twitter.com"}:
            return host
    return None


def stories(folder, language):
    base = next(folder.glob("pheme/raw/pheme-rumour-scheme-dataset"))
    labels = {}
    for line in (base / f"annotations/{language}-scheme-annotations.json").read_text().splitlines():
        if line.startswith("{"):
            row = json.loads(line)
            labels[str(row["tweetid"])] = row
    out = defaultdict(lambda: {"first": [], "agreed": [], "replies": 0, "outcome": None})
    for path in sorted((base / "threads" / language).glob("*/*/annotation.json")):
        about, thread = json.loads(path.read_text()), path.parent
        story = out[thread.parent.name, about.get("category")]
        yes, no = str(about.get("true")) == "1", str(about.get("misinformation")) == "1"
        story["outcome"] = "true" if yes and not no else "false" if no and not yes else "open"
        for file in sorted(thread.glob("source-tweets/[0-9]*.json")):
            label = labels.get(file.stem)
            if label and label.get("support") == "supporting":
                tweet = json.loads(file.read_text())
                story["first"].append((str(tweet["user"]["id"]), kinds(label), site(tweet)))
        for file in sorted(thread.glob("reactions/[0-9]*.json")):
            label = labels.get(file.stem)
            if label:
                story["replies"] += 1
                if label.get("responsetype-vs-source") == "agreed":
                    story["agreed"].append(kinds(label))
    return list(out.values())


def count(story):
    """N, first tweets, documented origins U, and open ends T."""
    origins, still_open = set(), 0
    for account, evidence, host in story["first"]:
        if evidence & OWN:
            origins.add(("account", account))
        elif "url-given" in evidence and host:
            origins.add(("site", host))
        else:
            still_open += 1
    return {"messages": len(story["first"]) + len(story["agreed"]), "first tweets": len(story["first"]),
            "origins": len(origins), "own evidence": sum(k == "account" for k, _ in origins), "open": still_open}


def auc(score, truth):
    """Chance that a true story scores higher than a false one. Ties count one half."""
    a, b = score[truth], score[~truth]
    return ((a[:, None] > b).sum() + (a[:, None] == b).sum() / 2) / (len(a) * len(b))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    found = stories(args.data, "de" if args.pilot else "en")
    evidence = Counter("own" if e & OWN else "points to a source" if e & POINTS else "none that can be followed"
                       for s in found for _, e, _ in s["first"])
    agreed = [e for s in found for e in s["agreed"]]
    rng = np.random.default_rng(1400)
    by_story = [(sum(bool(e & (OWN | POINTS)) for e in s["agreed"]), len(s["agreed"])) for s in found if s["agreed"]]
    pairs = np.array(by_story, dtype=float).reshape(-1, 2)
    draw = pairs[rng.integers(len(pairs), size=(DRAWS, len(pairs)))].sum(axis=1) if len(pairs) else np.ones((1, 2))
    out = {"pilot": args.pilot, "stories": len(found), "outcomes": dict(Counter(s["outcome"] for s in found)),
           "supporting first tweets": sum(evidence.values()), "their evidence": dict(evidence),
           "replies with a label": sum(s["replies"] for s in found), "replies that agree": len(agreed),
           "agreeing replies with evidence": int(pairs[:, 0].sum()),
           "share": pairs[:, 0].sum() / max(len(agreed), 1),
           "share_low": np.quantile(draw[:, 0] / draw[:, 1], .025), "share_high": np.quantile(draw[:, 0] / draw[:, 1], .975)}
    known = [s for s in found if s["outcome"] != "open" and s["first"]]
    counts = [count(s) for s in known]
    truth = np.array([s["outcome"] == "true" for s in known])
    out["stories with an outcome"] = {"true": int(truth.sum()), "false": int((~truth).sum())}
    if truth.any() and not truth.all():
        score = {k: np.array([c[k] for c in counts], dtype=float) for k in counts[0]}
        out["mean"] = {k: {"true": v[truth].mean(), "false": v[~truth].mean()} for k, v in score.items()}
        out["auc"] = {k: auc(v, truth) for k, v in score.items()}
        good, bad = np.flatnonzero(truth), np.flatnonzero(~truth)
        gaps = {k: [] for k in ("messages", "first tweets")}
        own = []
        for _ in range(DRAWS):
            pick = np.concatenate([rng.choice(good, len(good)), rng.choice(bad, len(bad))])
            u = auc(score["origins"][pick], truth[pick])
            own.append(u)
            for k in gaps:
                gaps[k].append(u - auc(score[k][pick], truth[pick]))
        out["auc of origins, interval"] = np.quantile(own, [.025, .975])
        out["origins minus other"] = {k: {"mean": out["auc"]["origins"] - out["auc"][k],
                                          "low": np.quantile(v, .025), "high": np.quantile(v, .975)} for k, v in gaps.items()}
        out["conditions"] = {
            "origins separate true from false": bool(np.quantile(own, .025) > .5),
            "origins beat first tweets": bool(out["origins minus other"]["first tweets"]["low"] > 0),
            "origins beat messages": bool(out["origins minus other"]["messages"]["low"] > 0)}
    out["at most 30% of agreeing replies have evidence"] = bool(out["share"] <= .3)
    args.out.mkdir(parents=True, exist_ok=True)
    save_json(args.out / "analysis.json", out)
    print((args.out / "analysis.json").read_text())


if __name__ == "__main__":
    main()
