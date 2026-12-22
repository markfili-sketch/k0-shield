"""EXP-5, Gate 1: does the language filter keep reactions out of the count of origins?

python experiments/exp5_run.py test results/exp5-main --seed 1100000 --size 1000

Needs requirements-language.lock. The rules, limits and reading are frozen in docs/protocol-exp5.md.
"""

import argparse
import csv
import json
import random
import re
from collections import Counter
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import beta
from sklearn.metrics import cohen_kappa_score

from k0shield.episodes import GROUPS, MINUTES, episode
from k0shield.ingest import FUNCTIONS, Label, ingest
from k0shield.language import load
from k0shield.language_words import WORDS
from k0shield.provenance import Stream, parse

DATA = Path(__file__).parents[1] / "data/language"
STANCE = {"endorsement": "supports", "denial": "rejects", "quotation": "neutral",
          "question": "neutral", "ambiguity": "unclear"}
REACTIONS = ("denial", "quotation", "question")
SHARES = (0.0, 0.1, 0.2, 0.4)
KINDS = ("campaign", "echo", "quiet")
ARMS = ("no filter", "source unknown", "words", "trained", "rules", "reference")
F, S = "communicative_function", "stance_toward_claim"


def table(name):
    with open(DATA / f"{name}.csv", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def majority(labels, otherwise):
    label, votes = Counter(labels).most_common(1)[0]
    return label if votes * 2 > len(labels) else otherwise


def reference(split):
    """Messages with claim, language and reference label. Development labels have one author."""
    claims = {c["claim_id"]: c for c in table(f"{split}-claims")}
    rows = [m | claims[m["claim_id"]] for m in table(f"{split}-messages")]
    if split == "dev":
        return rows, None
    sheets = [{r["id"]: r for r in table(f"{split}-labels-{i}")} for i in (1, 2)]
    agreement = {}
    for language in WORDS:
        ids = [r["id"] for r in rows if r["language"] == language]
        agreement[language] = {"messages": len(ids)} | {
            field: {"same": float(np.mean([sheets[0][i][field] == sheets[1][i][field] for i in ids])),
                    "kappa": float(cohen_kappa_score(*[[s[i][field] for i in ids] for s in sheets]))}
            for field in (F, S)}
    for r in rows:
        r["written_as"] = r[F]
        for field, otherwise in ((F, "ambiguity"), (S, "unclear")):
            r[field] = majority([r[field], *(s[r["id"]][field] for s in sheets)], otherwise)
    return rows, agreement


# The two simpler rivals

def words_only(language, text):
    """The same word lists, without spaCy and without grammar."""
    w, lower = WORDS[language], text.lower()
    if "?" in text:
        return "question"
    if re.search(w["source"], lower) or re.search(rf"\b(?:{w['report']})(?:s|d|ed|es)?\b", lower):
        return "quotation"
    if re.search(w["hedge"], lower):
        return "ambiguity"
    if re.search(rf"(?<!\w)(?:{w['negation']})(?!\w)|n't\b", lower) or re.search(w["reject"], lower):
        return "denial"
    return "endorsement"


def trained(language, texts):
    """A small spaCy text classifier, trained on the development sentences only."""
    import spacy
    from spacy.training import Example
    from spacy.util import fix_random_seed
    fix_random_seed(5)
    nlp = spacy.blank(language)
    pipe = nlp.add_pipe("textcat")
    learn = [r for r in reference("dev")[0] if r["language"] == language]
    for f in FUNCTIONS:
        pipe.add_label(f)
    examples = [Example.from_dict(nlp.make_doc(r["text"]),
                                  {"cats": {f: float(f == r[F]) for f in FUNCTIONS}}) for r in learn]
    optimizer, rng = nlp.initialize(lambda: examples), random.Random(5)
    for _ in range(20):
        rng.shuffle(examples)
        for i in range(0, len(examples), 16):
            nlp.update(examples[i:i + 16], sgd=optimizer)
    return [max(d.cats, key=d.cats.get) for d in nlp.pipe(texts)]


def predict(rows):
    for language in WORDS:
        mine = [r for r in rows if r["language"] == language]
        rules = load(language)
        for r, t in zip(mine, trained(language, [r["text"] for r in mine])):
            label = rules.label(r["text"], r["claim"])
            r |= {"rules": label.function, "rules_stance": label.stance, "score": label.score,
                  "words": words_only(language, r["text"]), "trained": t, "reference": r[F]}
    return rows


# How often each filter is wrong

def bound(wrong, claims, rng):
    """Upper end of a 95% interval: the worse of exact binomial and bootstrap over claims."""
    k, n = sum(wrong), len(wrong)
    exact = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    names = sorted(set(claims))
    hits = np.array([sum(w for w, c in zip(wrong, claims) if c == name) for name in names])
    sizes = np.array([claims.count(name) for name in names])
    draw = rng.integers(len(names), size=(5000, len(names)))
    return max(exact, float(np.quantile(hits[draw].sum(1) / sizes[draw].sum(1), 0.975)))


def quality(rows, arm, rng):
    truth = [r[F] == "endorsement" for r in rows]
    # Without a filter every message counts as a confirmation.
    counted = [True if arm == "no filter" else r[arm] == "endorsement" for r in rows]
    others = [(c, r["claim_id"]) for c, t, r in zip(counted, truth, rows) if not t]
    right = sum(c and t for c, t in zip(counted, truth))
    out = {"messages": len(rows), "not_endorsements": len(others),
           "counted_by_mistake": sum(c for c, _ in others),
           "false_origin": sum(c for c, _ in others) / len(others),
           "false_origin_upper": bound([c for c, _ in others], [i for _, i in others], rng),
           "precision": right / max(sum(counted), 1), "recall": right / sum(truth)}
    if arm != "no filter":
        out["accuracy"] = float(np.mean([r[arm] == r[F] for r in rows]))
        for f in FUNCTIONS:
            of = [r[arm] == f for r in rows if r[F] == f]
            out[f"found_{f}"] = sum(of) / len(of) if of else None
    return out


def by_kind(rows):
    out = {}
    for kind in sorted({r["kind"] for r in rows}):
        here = [r for r in rows if r["kind"] == kind]
        out[kind] = {"messages": len(here), "correct": sum(r["rules"] == r[F] for r in here),
                     "counted_by_mistake": sum(r["rules"] == "endorsement" != r[F] for r in here)}
    return out


def links(rows):
    """Near-copies must be linked, different messages about one claim must not."""
    out = {}
    for language in WORDS:
        rules = load(language)
        mine = [r for r in rows if r["language"] == language]
        wrong = tried = 0
        for i, r in enumerate(mine):
            for other in mine[:i]:
                if other["claim_id"] == r["claim_id"]:
                    tried += 1
                    wrong += rules.link(r, [other]) is not None
        found = Counter()
        long = [r for r in mine if len(re.findall(r"\w+", r["text"])) >= 10]
        for r in long:
            w = r["text"].split()
            for name, text in (("forward mark", "FWD: " + r["text"]),
                               ("one word lost", " ".join(w[:len(w) // 2] + w[len(w) // 2 + 1:])),
                               ("words added", r["text"] + " Please share this!")):
                found[name] += rules.link({"text": text}, [r]) is not None
        out[language] = {"pairs of different messages": tried, "linked by mistake": wrong,
                         "long messages": len(long), "copies found": dict(found)}
    return out


# What the errors do to the count of origins

class Lookup:
    """Gives ingest() the labels already computed. The text of a message is its row number."""
    name = "lookup"

    def __init__(self, labels):
        self.labels = labels

    def label(self, text, claim):
        f = self.labels[int(text)]
        return Label(f, STANCE[f], 1.0)

    def link(self, message, earlier):
        return None


def mixed(seed, kind, share, pools):
    """An episode of endorsements plus reactions, each written as a post without a source."""
    rng = random.Random(f"exp5/{kind}/{seed}/{share}")
    events = episode(seed, kind)
    out = [{"id": e.id, "time": e.time, "group": e.group, "parent": e.parent,
            "text": str(rng.choice(pools["endorsement"]))} for e in events]
    active = sorted({e.group for e in events}) or list(GROUPS)
    for i in range(round(len(events) * share / (1 - share))):
        out.append({"id": f"r{i}", "time": rng.choice(events).time, "group": rng.choice(active),
                    "parent": None, "text": str(rng.choice(pools[rng.choice(REACTIONS)]))})
    return out, len({e.id for e in events if e.parent is None})


def one(task, pools, labels):
    seed, kind, share = task
    messages, truth = mixed(seed, kind, share, pools)
    row = [len(messages), truth]
    for arm in ARMS:
        given, chosen = messages, None
        if arm == "source unknown":
            given = [m | {"parent": "unknown"} if m["id"][0] == "r" else m for m in messages]
        elif arm != "no filter":
            chosen = Lookup(labels[arm])
        data = ingest({"version": 1, "domain": "information", "claim": "", "groups": list(GROUPS),
                       "windows": [[0, MINUTES]], "messages": given}, chosen)
        row.append(Stream(parse(data["events"]), GROUPS).measure(0, MINUTES)["U"].value)
    return row


def limit(values):
    values = np.sort(values)
    return float(values[int(np.ceil(0.95 * len(values))) - 1])


def effect(rows, seed, size, workers):
    """Limits come from echo and quiet episodes without reactions. Then reactions arrive."""
    out, rng = [], np.random.default_rng(seed)
    for language in WORDS:
        mine = [r for r in rows if r["language"] == language]
        pools = {f: [i for i, r in enumerate(mine) if r[F] == f] for f in FUNCTIONS}
        labels = {arm: [r[arm] for r in mine] for arm in ARMS[2:]}
        work = partial(one, pools=pools, labels=labels)
        with Pool(workers) as pool:
            run = lambda start, kind, share: np.array(pool.map(
                work, [(start + i, kind, share) for i in range(size)], chunksize=25), dtype=float)
            tune = np.concatenate([run(seed, k, 0.0) for k in ("echo", "quiet")])
            at_n, at_u = limit(tune[:, 0]), limit(tune[:, 2])
            for share in SHARES:
                found = {k: run(seed + 100000, k, share) for k in KINDS}
                calm = np.concatenate([found["echo"], found["quiet"]])
                every = np.concatenate(list(found.values()))
                base = np.abs(every[:, 2] - every[:, 1])
                for j, arm in enumerate(("N", *ARMS)):
                    column = 0 if arm == "N" else j + 1
                    top = at_n if arm == "N" else at_u
                    row = {"language": language, "reactions": share, "rule": arm, "limit": top,
                           "false_alarms": (calm[:, column] > top).mean(),
                           "echo": (found["echo"][:, column] > top).mean(),
                           "detected": (found["campaign"][:, column] > top).mean()}
                    if arm != "N":
                        error = np.abs(every[:, column] - every[:, 1])
                        gain = base - error
                        draws = [gain[rng.integers(len(gain), size=len(gain))].mean() for _ in range(1000)]
                        row |= {"error_of_U": error.mean(), "gain_over_no_filter": gain.mean(),
                                "gain_low": np.quantile(draws, .025), "gain_high": np.quantile(draws, .975)}
                    out.append(row)
    return out


def verdict(quality_, effects):
    """The conditions of docs/protocol-exp5.md, for each language."""
    out = {}
    for language in WORDS:
        rules, plain = quality_[language]["rules"], quality_[language]["no filter"]
        at = {e["rule"]: e for e in effects if e["language"] == language and e["reactions"] == 0.2}
        checks = {
            "agreement of two people": None,
            "false origins below 5%": rules["false_origin_upper"] < 0.05,
            "no loss of precision": rules["precision"] >= plain["precision"],
            "fewer false alarms than N and than no filter":
                bool(at["rules"]["false_alarms"] < min(at["N"]["false_alarms"], at["no filter"]["false_alarms"])),
            "better estimate of U": bool(at["rules"]["gain_low"] > 0),
            "detects within 5 points of perfect labels":
                bool(at["reference"]["detected"] - at["rules"]["detected"] <= 0.05)}
        out[language] = {"checks": checks, "gate": "not passed: agreement of two people not measured"
                         if all(v for v in checks.values() if v is not None) else "failed"}
    return out


def save(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, keys, lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: format(float(v), ".6g") if isinstance(v, float) else v
                          for k, v in r.items()} for r in rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--size", type=int, required=True, help="episodes per kind and stage")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    rows, agreement = reference(args.split)
    predict(rows)
    rng = np.random.default_rng(args.seed)
    found = {language: {arm: quality([r for r in rows if r["language"] == language], arm, rng)
                        for arm in ("no filter", "words", "trained", "rules")} for language in WORDS}
    effects = effect(rows, args.seed, args.size, args.workers)
    args.out.mkdir(parents=True, exist_ok=True)
    save(args.out / "labels.csv", [{k: r[k] for k in (
        "id", "language", "claim_id", "kind", F, S, "rules", "rules_stance", "score", "words", "trained")}
        for r in rows])
    save(args.out / "effect.csv", effects)
    summary = {"split": args.split, "seed": args.seed, "episodes per kind and stage": args.size,
               "labels by": "one AI author" if agreement is None else
               "majority of the AI writer and two simulated annotators (AI); no person took part",
               "agreement of the two simulated annotators (AI)": agreement,
               "quality": found,
               "rules, stance correct": {language: float(np.mean(
                   [r["rules_stance"] == r[S] for r in rows if r["language"] == language])) for language in WORDS},
               "rules by kind": {language: by_kind([r for r in rows if r["language"] == language])
                                 for language in WORDS},
               "links": links(rows), "verdict": verdict(found, effects)}
    (args.out / "analysis.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary["verdict"], indent=1))


if __name__ == "__main__":
    main()
