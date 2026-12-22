"""Second program for EXP-14, without code from experiments/exp14_run.py.

python -m replication.pheme build/external results/exp14-main
"""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SHORT = "t.co bit.ly ow.ly goo.gl tinyurl.com dlvr.it buff.ly is.gd ift.tt trib.al fb.me twitter.com".split()


def main(data, results):
    want = json.loads((results / "analysis.json").read_text())
    base = data / "pheme/raw/pheme-rumour-scheme-dataset"
    outcome, sources, messages, firsts = {}, defaultdict(set), defaultdict(int), defaultdict(int)
    story_of = {}
    for path in (base / "threads/en").glob("*/*/annotation.json"):
        a = json.loads(path.read_text())
        story = story_of[path.parent.name] = (path.parts[-3], a.get("category"))
        outcome[story] = (str(a.get("true")), str(a.get("misinformation")))
    agree = proved = 0
    for line in (base / "annotations/en-scheme-annotations.json").read_text().splitlines():
        if not line.startswith("{"):
            continue
        r = json.loads(line)
        story, evidence = story_of[r["threadid"]], r.get("evidentiality", "")
        folder = next((base / "threads/en").glob(f"*/{r['threadid']}"))
        if r["tweetid"] != r["threadid"]:
            if r.get("responsetype-vs-source") == "agreed" and (folder / f"reactions/{r['tweetid']}.json").exists():
                agree += 1
                messages[story] += 1
                proved += bool(re.search(r"witnessed|picture|url-given|(?<!unverifiable-)source-quoted", evidence))
        elif r.get("support") == "supporting":
            messages[story] += 1
            firsts[story] += 1
            tweet = json.loads((folder / f"source-tweets/{r['tweetid']}.json").read_text())
            if re.search("witnessed|picture", evidence):
                sources[story].add(tweet["user"]["id"])
            elif "url-given" in evidence:
                hosts = [re.sub(r"^\w+://(www\.)?([^/:?#]+).*", r"\2", u["expanded_url"] or "").lower()
                         for u in tweet["entities"]["urls"]]
                hosts = [h for h in hosts if h and h not in SHORT]
                sources[story].update(hosts[:1])
    assert (agree, proved) == (want["replies that agree"], want["agreeing replies with evidence"]), (agree, proved)
    true = [s for s, o in outcome.items() if o == ("1", "0") and firsts[s]]
    false = [s for s, o in outcome.items() if o[0] != "1" and o[1] == "1" and firsts[s]]
    for name, score in (("origins", lambda s: len(sources[s])), ("first tweets", firsts.get), ("messages", messages.get)):
        value = sum((score(t) > score(f)) + (score(t) == score(f)) / 2 for t in true for f in false) / len(true) / len(false)
        assert abs(value - want["auc"][name]) < 6e-6, (name, value)
        print(f"ok  {name}: {value:.4f}")
    print(f"ok  {proved} of {agree} agreeing replies with evidence")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
