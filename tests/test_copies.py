"""Joining posts that repeat an earlier text."""

import json
from pathlib import Path

import pytest

from k0shield.copies import Copies, plain
from k0shield.ingest import ingest
from k0shield.pipeline import report

TEXT = "The town library will close for ever in May, says my cousin who works there"


def post(i, text, **more):
    return {"id": f"m{i}", "time": i, "group": "AB"[i % 2], "text": text} | more


def data(messages, domain="information"):
    return {"version": 1, "domain": domain, "claim": "The library closes", "groups": ["A", "B"],
            "windows": [[0, 100]], "messages": messages}


def test_equal_texts_give_one_origin():
    posts = [post(i, f"{'Please share! ' * (i % 2)}{TEXT} http://t.co/{i}", parent=None) for i in range(8)]
    before = report(ingest(data(posts)))["windows"][0]["measures"]
    after = report(ingest(data(posts), join_copies=True))["windows"][0]["measures"]
    assert (before["U"].value, before["U"].state) == (8, "derived")
    assert (after["U"].value, after["U"].state, after["N"].value) == (1, "estimated", 8)


def test_what_a_person_wrote_is_never_changed():
    out = ingest(data([post(0, TEXT, parent=None), post(1, TEXT, parent=None, origin="notice"),
                       post(2, "Something else entirely, about the swimming pool", parent=None),
                       post(3, TEXT, parent="m2"), post(4, TEXT)]), join_copies=True)
    parents = [e["parent"] for e in out["events"]]
    assert parents == [None, None, None, "m2", "m0"] and out["events"][1]["origin"] == "notice"


def test_short_and_different_texts_stay_apart():
    out = ingest(data([post(0, "It is true!", parent=None), post(1, "It is true!", parent=None),
                       post(2, TEXT, parent=None),
                       post(3, "I walked past the library and the door had a closing notice", parent=None)]),
                 join_copies=True)
    assert [e["parent"] for e in out["events"]] == [None] * 4


def test_a_campaign_of_equal_emails_is_never_joined():
    with pytest.raises(ValueError, match="only in the domain information"):
        ingest(data([post(0, TEXT)], "cyber"), join_copies=True)


def test_best_and_earliest_text_wins():
    c = Copies()
    assert c.find("a", TEXT) is None and c.find("b", TEXT + " and so do I")[0] == "a"
    assert c.find("c", TEXT) == ("a", 1.0)
    assert plain("求转！@someone 小区 http://t.cn/abc 123") == "求转小区123"


def test_joining_never_closes_a_circle():
    posts = [post(0, TEXT, parent="m2"), post(1, "Something else about the swimming pool here", parent=None),
             post(2, TEXT, parent=None)]
    for p in posts:
        p["time"] = 0
    out = ingest(data(posts), join_copies=True)
    assert [e["parent"] for e in out["events"]] == ["m2", None, None]


def test_exp15_page_matches_the_saved_results():
    root = Path(__file__).parents[1]
    page = (root / "docs/results-exp15.md").read_text(encoding="utf-8")
    r = json.loads((root / "results/exp15-main/analysis.json").read_text())
    a, b = r["joined (main)"], r["shorter text only"]
    for name in ("copied", "changed a little", "rewritten"):
        cells = [" of ".join(map(str, x["joined"][name])) for x in (a, b)]
        assert f"| {name.capitalize()} | {cells[0]} | {cells[1]} |" in page
    assert a["joined"]["independent"] == b["joined"]["independent"] == [0, 38]
    assert (a["copies found"], b["copies found"]) == (6, 38)
    for t, true in r["true origins"].items():
        assert (f"| {t} | {true} | {true + r['no joining, error by task'][t]} | {a['U by task'][t]:.1f} "
                f"| {b['U by task'][t]:.1f} |") in page
    assert list(r["conditions"].values()) == [True, False, False]
