"""The optional language filter and the numbers of docs/language.md."""

import csv
import json
import socket
import sys
from pathlib import Path

import pytest

from k0shield.ingest import ingest

ROOT = Path(__file__).parents[1]
LIBRARY = {"en": ("The town library will close in May.", {
    "The town library will close in May.": ("endorsement", "supports"),
    "The town library will not close in May.": ("denial", "rejects"),
    "The mayor said that the town library will close in May.": ("quotation", "neutral"),
    "The mayor denies that the town library will close in May.": ("quotation", "neutral"),
    "Will the town library close in May?": ("question", "neutral"),
    "Maybe the town library will close in May.": ("ambiguity", "unclear")}),
    "it": ("La biblioteca comunale chiuderà a maggio.", {
        "La biblioteca comunale chiuderà a maggio.": ("endorsement", "supports"),
        "La biblioteca comunale non chiuderà a maggio.": ("denial", "rejects"),
        "Il sindaco nega che la biblioteca chiuderà a maggio.": ("quotation", "neutral"),
        "La biblioteca comunale chiuderà a maggio?": ("question", "neutral"),
        "Forse la biblioteca comunale chiuderà a maggio.": ("ambiguity", "unclear")})}


def table(path):
    with open(ROOT / path, encoding="utf-8") as file:
        return list(csv.DictReader(file))


@pytest.fixture(scope="module")
def filters():
    pytest.importorskip("spacy")
    from k0shield.language import load
    try:
        return {language: load(language) for language in LIBRARY}
    except ValueError as error:
        pytest.skip(str(error))


@pytest.mark.parametrize("language", LIBRARY)
def test_basic_sentences(filters, language):
    claim, cases = LIBRARY[language]
    for text, expected in cases.items():
        label = filters[language].label(text, claim)
        assert (label.function, label.stance) == expected, text


def test_saved_labels_are_reproduced_offline(filters, monkeypatch):
    monkeypatch.setattr(socket, "socket", lambda *a, **k: pytest.fail("network used"))
    claims = {c["claim_id"]: c for c in table("data/language/test-claims.csv")}
    saved = {r["id"]: r for r in table("results/exp5-main/labels.csv")}
    for m in table("data/language/test-messages.csv"):
        claim = claims[m["claim_id"]]
        label = filters[claim["language"]].label(m["text"], claim["claim"])
        assert (label.function, label.stance) == (saved[m["id"]]["rules"], saved[m["id"]]["rules_stance"])


def messages():
    claim, cases = LIBRARY["en"]
    return {"version": 1, "domain": "information", "claim": claim, "groups": ["A", "B"],
            "windows": [[0, 60]], "messages": [
                {"id": f"m{i}", "time": i, "group": "A", "parent": None, "text": text}
                for i, text in enumerate(cases)]}


def test_reactions_are_neither_origins_nor_copies(filters):
    out = ingest(messages(), filters["en"])
    assert {e["id"]: e["parent"] for e in out["events"]} == {"m0": None, "m5": "unknown"}
    assert [r["function"] for r in out["reactions"]] == ["denial", "quotation", "quotation", "question"]
    assert "library" not in json.dumps(out)              # texts never reach the output


def test_guessed_links_stay_estimates(filters):
    text = "The town library will close in May, and the staff will move to the new building near the station."
    data = messages() | {"messages": [
        {"id": "a", "time": 0, "group": "A", "parent": None, "text": text},
        {"id": "b", "time": 1, "group": "B", "text": text + " Please share this!"}]}
    copy = ingest(data, filters["en"])["events"][1]
    assert copy["parent"] == "a" and 0 < copy["score"] < 1


def test_off_by_default_and_clear_error_without_spacy(monkeypatch):
    assert "filter" not in ingest(messages())
    from k0shield.language import load
    monkeypatch.setitem(sys.modules, "spacy", None)
    with pytest.raises(ValueError, match="needs spaCy"):
        load("en")
    with pytest.raises(ValueError, match="no filter for language"):
        load("fr")


# The document against the saved results

DOC = (ROOT / "docs/language.md").read_text(encoding="utf-8")
DATA = json.loads((ROOT / "results/exp5-main/analysis.json").read_text())
NAMES = {"en": "English", "it": "Italian"}


def percent(x):
    return f"{100 * float(x):.1f}%"


def test_quality_table_and_a_second_count():
    """The central shares are counted again here from the saved labels, without the experiment code."""
    rows = table("results/exp5-main/labels.csv")
    for language, name in NAMES.items():
        for arm, label in (("rules", "Rules with spaCy"), ("words", "Same words, no grammar"),
                           ("trained", "Small trained classifier")):
            mine = [r for r in rows if r["language"] == language]
            real = [r for r in mine if r["communicative_function"] == "endorsement"]
            other = [r for r in mine if r["communicative_function"] != "endorsement"]
            wrong = sum(r[arm] == "endorsement" for r in other) / len(other)
            found = sum(r[arm] == "endorsement" for r in real) / len(real)
            right = sum(r[arm] == r["communicative_function"] for r in mine) / len(mine)
            top = DATA["quality"][language][arm]["false_origin_upper"]
            assert f"| {name} | {label} | {percent(wrong)} | {percent(top)} | {percent(found)} | {percent(right)} |" in DOC


def test_hard_cases_and_links():
    kinds = DATA["rules by kind"]
    for kind, label in (("irony", "Irony, correct"), ("implicit", "Implicit, correct"),
                        ("quoted_denial", "Quotation of a denial, correct")):
        cells = " | ".join(f"{kinds[g][kind]['correct']} of {kinds[g][kind]['messages']}" for g in NAMES)
        assert f"| {label} | {cells} |" in DOC
        assert not any(kinds[g][kind]["counted_by_mistake"] for g in NAMES)
    assert sum(k["counted_by_mistake"] for g in NAMES for k in kinds[g].values()) == 17
    assert sum(kinds[g]["correction"]["counted_by_mistake"] for g in NAMES) == 6
    links = DATA["links"].values()
    assert sum(v["pairs of different messages"] for v in links) == 2700
    assert not any(v["linked by mistake"] for v in links)
    assert sum(v["copies found"]["one word lost"] for v in links) == 376
    assert sum(v["long messages"] for v in links) == 536
    assert all(v["copies found"][k] == v["long messages"] for v in links for k in ("forward mark", "words added"))


def test_effect_table_and_verdict():
    rows = {(r["language"], r["rule"]): r for r in table("results/exp5-main/effect.csv")
            if r["reactions"] == "0.2"}
    for rule, label in (("N", "Number of messages $N$"), ("no filter", "$U$, no filter"),
                        ("rules", "$U$, rules with spaCy"), ("reference", "$U$, reference labels"),
                        ("source unknown", '$U$, no filter, source written as "unknown"')):
        cells = " | ".join(percent(rows[g, rule][k]) for g in NAMES for k in ("false_alarms", "detected"))
        assert f"| {label} | {cells} |" in DOC
    for g in NAMES:
        assert DATA["verdict"][g]["gate"] == "failed"
        assert list(DATA["verdict"][g]["checks"].values()) == [None, False, True, True, False, False]


def test_simulated_annotators_are_named_as_such():
    agreement = DATA["agreement of the two simulated annotators (AI)"]
    assert all(v["communicative_function"]["same"] == 1 for v in agreement.values())
    for path in ("docs/language.md", "docs/protocol-exp5.md", "data/language/README.md"):
        text = (ROOT / path).read_text(encoding="utf-8").lower()
        assert "simulated annotators (ai)" in text and "not" in text


def test_count_of_origins_against_a_second_count():
    """Follow the parents with a few lines that share nothing with provenance.py."""
    pytest.importorskip("sklearn")
    pytest.importorskip("spacy")
    from experiments.exp5_run import ARMS, one, mixed
    pools = {f: [i] for i, f in enumerate(("endorsement", "denial", "quotation", "question", "ambiguity"))}
    names = list(pools)
    labels = {arm: names for arm in ARMS[2:]} | {"words": ["endorsement"] * 5, "rules": ["ambiguity"] + names[1:]}
    for seed in range(40):
        for kind in ("campaign", "echo", "quiet"):
            raw, truth = mixed(seed, kind, 0.2, pools)
            row = dict(zip(("N", "truth", *ARMS), one((seed, kind, 0.2), pools, labels)))
            originals = sum(m["parent"] is None and m["text"] == "0" for m in raw)
            reactions = sum(m["parent"] is None and m["text"] != "0" for m in raw)
            assert row["N"] == len(raw) and row["truth"] == truth == originals
            assert row["no filter"] == row["words"] == originals + reactions
            assert row["reference"] == row["source unknown"] == originals
            assert row["rules"] == 0
