"""The test with people is ready, and its scoring cannot turn a rehearsal into a result."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "usertest"))

import build
import score


def made(group, right, participant="person", proof="no"):
    return {"version": 1, "participant": participant, "group": group, "language": "en", "answers": [
        {"case": c, "origins": answer if i < right else "many" if answer != "many" else "one",
         "action": "verify", "proof": proof, "sure": 3, "seconds": 50}
        for i, (c, answer) in enumerate(score.CASES.items())]}


def test_page_is_current_and_sends_nothing():
    subprocess.run([sys.executable, "usertest/build.py", "--check"], cwd=ROOT, check=True)
    page = (ROOT / "usertest/index.html").read_text()
    assert "default-src 'none'" in page
    for word in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "localStorage"):
        assert word not in page


def test_expected_answers_follow_from_the_records():
    for c in build.content()["cases"]:
        low, high = c["panel"]["low"], c["panel"]["high"]
        name = lambda n: "one" if n == 1 else "few" if n < 4 else "many"
        assert c["answer"] == (name(low) if name(low) == name(high) else "unknown")


def test_both_groups_see_the_same_records():
    for language in ("en", "it"):
        a, b = (build.plain(g, language).splitlines() for g in "AB")
        assert [x for x in b if x in a] == a and len(b) == len(a) + 6 * 6
        assert not any("{" in x for x in b)
    text = build.DATA["text"]
    assert text["en"].keys() == text["it"].keys()


def test_verdicts():
    some = [made("A", 2 + i % 2) for i in range(25)] + [made("B", 5) for _ in range(25)]
    assert "helped" in score.score(some)["verdict"]
    assert "too few" in score.score(some[1:])["verdict"]
    equal = [made(g, 2 + i % 3) for g in "AB" for i in range(25)]
    assert score.score(equal)["verdict"] == "no benefit shown"
    harm = some[:25] + [made("B", 5, proof="yes") for _ in range(25)]
    assert score.score(harm)["verdict"] == "no benefit shown"


def test_a_rehearsal_is_never_a_result():
    bots = [made(g, 5 if g == "B" else 1, "simulated") for g in "AB" for _ in range(40)]
    assert "nothing about people" in score.score(bots)["verdict"]
    for mixed in (bots + [made("A", 3)], [made("A", 1) | {"participant": None}, made("B", 1)]):
        with pytest.raises(ValueError):
            score.score(mixed)


def test_unfinished_files_are_refused():
    cut = made("A", 3)
    cut["answers"].pop()
    with pytest.raises(ValueError):
        score.score([cut, made("B", 3)])


def test_saved_rehearsal_is_marked():
    files = sorted((ROOT / "results/usertest-rehearsal").glob("round-*/*.json"))
    results = [json.loads(p.read_text()) for p in files]
    assert len(results) == 8 and {r["participant"] for r in results} == {"simulated"}
    right = [round(6 * score.person(r)["origins"]) for r in results]
    assert (sum(right[:3]), sum(right[3:6]), sum(right[6:])) == (11, 17, 11)
