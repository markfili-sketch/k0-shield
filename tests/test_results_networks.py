"""Every central number of docs/results-networks.md comes from a saved result."""

import csv
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
TEXT = (ROOT / "docs/results-networks.md").read_text().replace("\N{MINUS SIGN}", "-")


def read(path):
    return json.loads((ROOT / "results" / path).read_text())


def table(path):
    with open(ROOT / "results" / path) as file:
        return list(csv.DictReader(file))


def test_gate_2():
    data = read("exp9-main/analysis.json")
    for label, regime in (("Directed", "directed"), ("Mutual, uneven ties", "uneven")):
        part = data[regime]
        r = part["same family"]["cascade_k2s3"]
        g, mae = r["B2 to B3"], r["mae"]
        cells = " | ".join(f"{mae[k]:.2f}" for k in ("B0", "B1", "B2", "B3"))
        span = f"{g['gain']:.2f} ({g['low']:.2f} to {g['high']:.2f})".replace("-0.00)", "0.00)")
        assert f"| {label} | {cells} | {span} | Not useful |" in TEXT
        assert part["GATE"] == "not useful"
        others = [part["same family"], part["other families"], part["other learners"]]
        assert {v["verdict"] for o in others for v in o.values()} == {"not useful"}
        assert part["parity rule"]["verdict"] == part["added effect"]["5"]["verdict"] == "useful"
        assert part["added effect"]["2"]["verdict"] == "not useful"
    gain = lambda regime, *way: _dig(data[regime], *way)["B2 to B3"]["gain"]
    assert (f"removes {gain('directed', 'parity rule'):.1f} points of error in directed networks and "
            f"{gain('uneven', 'parity rule'):.1f} in the others") in TEXT
    for points in ("5", "2"):
        assert (f"({gain('directed', 'added effect', points):.1f} and "
                f"{gain('uneven', 'added effect', points):.1f})") in TEXT
    assert f"{gain('directed', 'other families', 'silent'):.2f} points in the family" in TEXT
    assert sum(read("exp9-main/manifest.json")["networks"].values()) == 11100


def _dig(data, *way):
    for step in way:
        data = data[step]
    return data


def test_checkers():
    tests = list(read("exp7-main/analysis.json")["primary"].values())
    for r in tests[:3]:
        assert f"{r['mean']:+.1f} ({r['low']:.1f} to {r['high']:.1f}) |" in TEXT
    r = tests[3]
    assert f"| {r['mean']:.1f} ({r['low']:.1f} to {r['high']:.1f}) |" in TEXT
    more = read("exp7-main/followup.json")
    reached = more["mean reached at 20% cross, half check, random order"]
    for label, net in (("Network of EXP-3", "lattice"), ("Random, equal ties", "random"),
                       ("Uneven ties", "uneven")):
        assert (f"| {label} | {reached[net + ' same']['mean']:.0f}% | "
                f"{reached[net + ' strong']['mean']:.0f}% |") in TEXT
    fewest = more["checkers until at most 5% of echoes reach half of those who do not check"]
    at_random = {v for k, v in fewest.items() if k.endswith("random")}
    assert (min(at_random), max(at_random)) == (40, 80)
    assert {v for k, v in fewest.items() if "uneven" in k and "first" in k} == {20, 30}
    main = read("exp7-main/analysis.json")["checkers for at most 5% of echoes"]
    assert {v for k, v in main.items() if "uneven" in k and "first" in k} == {20, 30}
    curves = table("exp7-main/curves.csv")
    assert {r["cascades"] for r in curves if (r["origins"], r["checkers"]) == ("1", "100")} == {"0"}
    price = [float(a["cascades"]) - float(b["cascades"]) for a in curves for b in curves
             if a["origins"] == b["origins"] == "5" and a["cross_share"] in ("0.1", "0.2")
             and (a["checkers"], b["checkers"]) == ("0", "100")
             and all(a[c] == b[c] for c in ("cross_share", "network", "thresholds", "order"))]
    assert len(price) == 36 and max(price) < 1


def test_stopping():
    data = read("exp8-main/analysis.json")
    for on, off in ((2, 1), (2, 2), (3, 1), (3, 2), (3, 3)):
        r = data[f"share 0.2, start {on}, go on {off}"]
        assert f"| {on} / {off} | {r['once']['mean']:.1f} | {r['for good']['mean']:.1f} |" in TEXT
    means = [f"{r['mean']:.1f}" for r in data["primary"].values()]
    assert f"{', '.join(means[:3])} and {means[3]} points" in TEXT
    settings = [v for k, v in data.items() if k.startswith("share")]
    assert len(settings) == 15
    assert all(v["still lit when nobody is held"] == 100 for v in settings)
    assert all(v["lit by one group"] == v["still lit when the source stops"] for v in settings)
    lit = lambda on: data[f"share 0.2, start {on}, go on {on}"]["held to light"]["mean"]
    assert f"About {lit(2):.0f} people" in TEXT and f"and {lit(3):.0f} with threshold 3" in TEXT


def test_topology():
    data = read("exp6-main/analysis.json")
    for share, label in (("0.1", "10%"), ("0.2", "20%")):
        part = data[f"share {share}"]["primary cascade_k2s3"]
        cells = " | ".join(f"{r['mean']:+.1f} ({r['low']:.1f} to {r['high']:.1f})"
                           for r in (part["more triangles"], part["longer distance"]))
        assert f"| {label} | {cells} |" in TEXT


@pytest.mark.parametrize("mark", ["@@", "TODO"])
def test_nothing_is_left_open(mark):
    assert mark not in TEXT
