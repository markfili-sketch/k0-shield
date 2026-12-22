"""The four stages and their contracts (docs/contracts.md)."""

import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from k0shield import cli
from k0shield.context import context
from k0shield.ingest import Label, ingest
from k0shield.pipeline import plain, report

ROOT = Path(__file__).parents[1]
SOURCE = ROOT / "src/k0shield"
SCHEMAS = {p.name.removesuffix("-v1.json"): json.loads(p.read_text())
           for p in (SOURCE / "schemas").glob("*.json")}


def valid(name, document):
    Draft202012Validator.check_schema(SCHEMAS[name])
    return Draft202012Validator(SCHEMAS[name]).is_valid(document)


def message(i, text, **more):
    return {"id": f"m{i}", "time": i, "group": "AB"[i % 2], "text": text} | more


MESSAGES = {"version": 1, "domain": "information", "claim": "The library will close in May",
            "groups": ["A", "B"], "windows": [[0, 5], [5, 10]], "messages": [
                message(0, "yes", parent=None, origin="notice"), message(1, "no", parent=None),
                message(2, "yes", parent="m1"), message(3, "quote", parent="m0"),
                message(4, "maybe", parent=None), message(5, "yes"), message(6, "yes again")]}


class Words:
    """A filter that knows four words. It only tests the contract."""
    name = "words 1"

    def label(self, text, claim):
        assert claim == MESSAGES["claim"]
        return {"yes": Label("endorsement", "supports", 0.9), "no": Label("denial", "rejects", 0.8),
                "quote": Label("quotation", "unclear", 0.7)}.get(
                    text.split()[0], Label("ambiguity", "unclear", 0.4))

    def link(self, message, earlier):
        return (earlier[0]["id"], 0.6) if "again" in message["text"] else None


def test_ingestion_without_a_filter():
    out = ingest(MESSAGES)
    assert valid("messages", MESSAGES) and valid("events", out)
    assert len(out["events"]) == 7 and "reactions" not in out
    assert out["events"][5]["parent"] == "unknown"
    assert "text" not in json.dumps(out)
    first = report(out)["windows"][0]["measures"]
    assert first["N"].state == "observed" and first["reactions"].state == "missing"


def test_a_denial_is_neither_a_confirmation_nor_a_copy():
    out = ingest(MESSAGES, Words())
    assert valid("events", out)
    assert [e["id"] for e in out["events"]] == ["m0", "m2", "m4", "m5", "m6"]
    assert [(r["id"], r["function"]) for r in out["reactions"]] == [("m1", "denial"), ("m3", "quotation")]
    parents = {e["id"]: e["parent"] for e in out["events"]}
    assert parents == {"m0": None, "m2": "m1", "m4": "unknown", "m5": "unknown", "m6": "m0"}
    first, second = report(out)["windows"]
    m = first["measures"]
    # The repeated denial and the doubtful text stay open: they never become origins.
    assert (m["N"].value, m["U"].value, m["U_high"].value) == (3, 1, 3)
    assert m["reactions"].value == {"denial": 1, "quotation": 1}
    assert second["measures"]["reactions"].value == {}


def test_a_filter_makes_every_measure_estimated():
    for w in report(ingest(MESSAGES, Words()))["windows"]:
        assert {v.state for v in w["measures"].values()} <= {"estimated", "missing"}


def test_reports_follow_the_schema():
    for data in (json.loads((ROOT / f"examples/{n}.json").read_text()) for n in ("emails", "news")):
        assert valid("events", data) and valid("report", json.loads(json.dumps(plain(report(data)))))
    assert valid("report", json.loads(json.dumps(plain(report(ingest(MESSAGES, Words()))))))


def test_schemas_and_code_refuse_the_same_events():
    good = ingest(MESSAGES)
    event = good["events"][0]
    for change in ({"name": "x"}, {"parent": "m1"}, {"score": 0.5}, {"id": ""}, {"time": "noon"}):
        broken = good | {"events": [event | change]}
        assert not valid("events", broken)
        with pytest.raises(ValueError):
            report(broken)
    for broken in (good | {"email": "x"}, good | {"reactions": []}, good | {"domain": "politics"},
                   good | {"version": 2}):
        assert not valid("events", broken)
        with pytest.raises(ValueError):
            report(broken)


def test_first_action():
    emails = json.loads((ROOT / "examples/emails.json").read_text())
    one, many = (w["priority_action"] for w in report(emails)["windows"])
    assert one["contact"] == ["e0"] and "no second origin" in one["text"]
    assert len(many["contact"]) == 2 and "known phone number" in many["text"]
    news = json.loads((ROOT / "examples/news.json").read_text())
    # Article and blog are one source: only one of them is on the list.
    assert report(news)["windows"][0]["priority_action"]["contact"] in (["article", "witness"],
                                                                        ["witness", "article"])
    lost = emails | {"events": [e | {"parent": "unknown"} for e in emails["events"]]}
    assert report(lost)["windows"][0]["priority_action"]["contact"] == []


def imports(path):
    found = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom):
            found |= {f"{'.' * node.level}{node.module or ''}"} | {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
    return found


def test_alerts_never_import_networks_or_k_theory():
    for name in ("provenance", "ingest", "pipeline", "prompt"):
        assert not imports(SOURCE / f"{name}.py") & {
            ".ktheory", ".measures", ".networks", ".threshold", ".context", "numpy", "socket",
            "urllib", "http", "requests", "subprocess"}
    code = ("import sys, k0shield.cli; assert not {'numpy', 'k0shield.context', 'k0shield.ktheory',"
            " 'k0shield.language'} & set(sys.modules)")
    subprocess.run([sys.executable, "-c", code], check=True)


def ring(n):
    return {"version": 1, "nodes": ["A", "B"] * (n // 2), "k": 2, "starters": [0, 1],
            "edges": [sorted((i, (i + d) % n)) for i in range(n) for d in (1, 2)]}


def test_context():
    assert valid("network", ring(20))
    rows = context(ring(20))
    assert rows[0]["reached"] == 1 and rows[-1]["reached"] == 0
    assert {r["state"] for r in rows} == {"heuristic"}
    assert all(r["reached"] == 1 for r in context(ring(20), origins=2))
    for broken in (ring(20) | {"k": 0}, ring(20) | {"starters": [0, 0]}, ring(20) | {"names": []}):
        with pytest.raises(ValueError):
            context(broken)


def test_commands(tmp_path, capsys):
    raw, events, net = tmp_path / "m.json", tmp_path / "e.json", tmp_path / "n.json"
    raw.write_text(json.dumps(MESSAGES))
    net.write_text(json.dumps(ring(20)))
    assert cli.main(["ingest", str(raw)]) == 0
    events.write_text(capsys.readouterr().out)
    assert cli.main(["measure", str(events)]) == 0
    assert "FIRST: Contact" in capsys.readouterr().out
    assert cli.main(["prompt", str(events)]) == 0
    assert "FIRST ACTION" in capsys.readouterr().out
    assert cli.main(["context", str(net), "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 11
    assert cli.main(["measure", str(raw)]) == 1
