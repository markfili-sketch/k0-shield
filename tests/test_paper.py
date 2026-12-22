"""Every central number of the paper comes from a saved result."""

import csv
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
PAPER = (ROOT / "paper/paper.md").read_text().replace("−", "-")


def read(path):
    return json.loads((ROOT / "results" / path).read_text())


def test_experiment_1():
    data = read("exp1-main/analysis.json")
    main = data["same family"]["cascade_k2s3"]
    for name, label in (("B0", "Average only"), ("K0 only", "K-theory only"),
                        ("B1", "Cross-group ties and spread of degrees"),
                        ("B2", "All classic measures (B2)"), ("B3", "Classic measures and K-theory (B3)")):
        assert f"| {label} | {main['mae'][name]:.2f} |" in PAPER
    g = main["B2 to B3"]
    assert f"{g['gain']:.2f} points of error (95% interval {g['low']:.2f} to {g['high']:.2f})" in PAPER
    groups = [data[k].values() for k in ("same family", "other families", "other learners")]
    assert {r["verdict"] for g in groups for r in g} | {data["single runs"]["verdict"]} == {"not useful"}
    s = data["sensitivity"]
    assert f"{s['5']['gain']:.2f} points ({s['5']['low']:.2f} to {s['5']['high']:.2f})" in PAPER
    assert f"it found {s['2']['gain']:.2f}" in PAPER
    d = data["other families"]["degrees"]["B2 to B3"]
    assert f"{d['gain']:.2f} points ({d['low']:.2f} to {d['high']:.2f})" in PAPER
    f = read("exp1-main/followup.json")["degrees"]
    assert f"alone gives {f['k0_log_exponent']['gain']:.2f}" in PAPER
    assert f"{f['k0_log_exponent of another network']['gain']:.2f} remains" in PAPER
    assert f"{f['bias of B2']:.1f} points too high" in PAPER
    assert data["k0"]["networks with free rank above 0"] == 0


def test_experiment_2():
    with open(ROOT / "results/exp2-main/detection.csv") as file:
        rows = {(float(r["lost"]), float(r["false_origin"]), r["limits_from"], r["score"]): r
                for r in csv.DictReader(file)}
    percent = lambda r, k: f"{100 * float(r[k]):.1f}%"
    for label, lost, false, limit in (
            ("None", 0, 0, "Clean data"), ("60% of origins lost", .6, 0, "Same quality"),
            ("60% of origins lost", .6, 0, "Clean data"), ("90% of origins lost", .9, 0, "Same quality"),
            ("90% of origins lost", .9, 0, "Clean data"),
            ("10% of copies look original", 0, .1, "Same quality"),
            ("10% of copies look original", 0, .1, "Clean data"),
            ("20% of copies look original", 0, .2, "Clean data")):
        r = rows[lost, false, limit.lower(), "U"]
        assert f"| {label} | {limit} | {percent(r, 'detected')} | {percent(r, 'false_alarms')} |" in PAPER
    assert all(float(r["gain_low"]) > 0 for k, r in rows.items() if k[2:] == ("same quality", "U"))
    assert {percent(r, "detected") for k, r in rows.items() if k[3] == "N"} == {"9.0%"}
    assert percent(rows[.2, 0, "clean data", "U_high"], "echo") == "75.7%"
    assert percent(rows[0, 0, "clean data", "U"], "newsletter") == "95.2%"
    # Unsafe means more than 10% of false alarms.
    unsafe = {k[1] for k, r in rows.items() if k[2:] == ("clean data", "U") and float(r["false_alarms"]) > .1}
    assert min(unsafe) == 0.1


def test_experiment_3():
    data = read("exp3-main/analysis.json")
    assert data["runs"] == 198000 and data["largest cost with five origins"] == 0
    tests = list(data["tests"].values())
    for t, label in zip(tests, ("20% (primary) | 30%", "10% | 10%", "50% | 30%")):
        assert f"| {label} | {t['mean']:.1f} | {t['low']:.1f} to {t['high']:.1f} |" in PAPER
    assert ", ".join(f"{t['mean']:.1f}%" for t in tests[3:5]) + f" and {tests[5]['mean']:.1f}%" in PAPER
    with open(ROOT / "results/exp3-main/curves.csv") as file:
        left = {(r["cross_share"], r["checking"]): float(r["cascades"]) for r in csv.DictReader(file)
                if r["checkers"] == "random" and r["origins"] == "1"}
    assert left["0.1", "0.4"] < 0.5 and left["0.2", "0.5"] == 0 and round(left["0.5", "0.5"], 1) == 0.4


def test_experiment_4():
    with open(ROOT / "results/exp4-main/separation.csv") as file:
        rows = {(r["invented"], r["forger"], r["measure"]): r for r in csv.DictReader(file)}
    lower = lambda n, f: f"{100 * (1 - float(rows[n, f, 'H_S']['chance'])):.1f}%"
    for n in ("1", "3", "10"):
        assert f"| {n} | {lower(n, 'unfollowed')} | {lower(n, 'burst')} | {lower(n, 'careful')} |" in PAPER
    clear = {k for k, r in rows.items() if float(r["high"]) < .4 or float(r["low"]) > .6}
    assert clear == {(n, f, "H_S") for n in ("1", "3", "10") for f in ("unfollowed", "burst")}
    assert all(.45 < float(r["low"]) and float(r["high"]) < .55
               for k, r in rows.items() if k[1] == "careful")


def test_experiment_5():
    """The paper repeats docs/language.md, which tests/test_language.py compares with the results."""
    full = (ROOT / "docs/language.md").read_text()
    for language, wrong, upper, found, campaigns in (("English", "3.8%", "7.4%", "12.2%", "14.0%"),
                                                     ("Italian", "4.3%", "8.0%", "11.1%", "13.0%")):
        assert f"| {language} | Rules with spaCy | {wrong} | {upper} | {found} |" in full
        assert campaigns in full
        for text in (f"{wrong} (up to {upper})", found, campaigns):
            assert text in PAPER


def test_experiments_6_to_9():
    """The paper repeats docs/results-networks.md, which tests/test_results_networks.py checks."""
    data = read("exp9-main/analysis.json")
    for regime, name in (("directed", "for directed networks"), ("uneven", "for uneven ones")):
        g = data[regime]["same family"]["cascade_k2s3"]["B2 to B3"]
        text = f"({g['low']:.2f} to {g['high']:.2f}) {name}".replace("-0.00)", "0.00)")
        assert f"{g['gain']:.2f}" in PAPER and text in PAPER
    h1, h2, _, h4 = read("exp7-main/analysis.json")["primary"].values()
    assert f"{-h1['mean']:.1f} points of cascades ({-h1['high']:.1f} to {-h1['low']:.1f})" in PAPER
    assert f"{h2['mean']:.1f} points ({h2['low']:.1f} to {h2['high']:.1f})" in PAPER
    assert f"up to {h4['mean']:.1f}% of true messages" in PAPER
    reached = read("exp7-main/followup.json")["mean reached at 20% cross, half check, random order"]
    assert f"still reaches {reached['lattice same']['mean']:.0f}% of them" in PAPER
    assert f"but {reached['uneven strong']['mean']:.0f}% when ties" in PAPER
    r = read("exp8-main/analysis.json")["share 0.2, start 2, go on 1"]
    assert f"{r['once']['mean']:.1f}% must stop at once" in PAPER
    assert f"{r['for good']['mean']:.1f}% must stop for good" in PAPER


def test_experiments_6_and_11_to_13():
    six = read("exp6-main/analysis.json")
    span = lambda r: f"({abs(r['low']):.1f} to {abs(r['high']):.1f})"
    many, near = six["share 0.2"]["primary cascade_k2s3"], six["share 0.1"]["primary cascade_k2s3"]
    r = many["more triangles"]
    assert f"add {r['mean']:.1f} points of cascades {span(r)}" in PAPER
    r = many["longer distance"]
    assert f"removes {-r['mean']:.1f} ({-r['high']:.1f} to {-r['low']:.1f})" in PAPER
    r = near["longer distance"]
    assert f"*adds* {r['mean']:.1f} points {span(r)}" in PAPER
    assert near["more triangles"]["low"] < 0 < near["more triangles"]["high"]
    readme = (ROOT / "README.md").read_text()
    replies = read("exp11-main/analysis.json")["main"]
    rules = replies["rules"]
    assert (f"counts {100 * rules['false origins']:.1f}% of the others as confirmations (up to "
            f"{100 * rules['upper end']:.1f}%) but finds only {100 * rules['confirmations found']:.1f}%") in PAPER
    assert f"{replies['replies']:,} replies" in PAPER and f"{replies['replies']:,} real replies" in readme
    posts = read("exp12-main/analysis.json")
    main, same = posts["similarity 0.6"], posts["identical text"]
    share = lambda r: f"{100 * r['false origins, share of recorded origins']:.1f}%"
    for text in (f"{main['recorded origins']:,}", f"{main['largest groups'][0]:,} accounts"):
        assert text in PAPER and text in readme
    assert f"{share(main)} repeat the text" in PAPER and f"and {share(same)} when it must be identical" in PAPER


def test_experiment_14():
    r = read("exp14-main/analysis.json")
    assert (f"{100 * r['share']:.0f}% do ({r['agreeing replies with evidence']} of {r['replies that agree']}, "
            f"interval {100 * r['share_low']:.0f}% to {100 * r['share_high']:.0f}%)") in PAPER
    assert f"with chance {r['auc']['origins']:.2f} (0.45 to 0.67" in PAPER
    counts = r["stories with an outcome"]
    assert f"With {counts['true']} true and {counts['false']} false stories" in PAPER
    readme = (ROOT / "README.md").read_text()
    assert f"In {r['stories']} real stories, {100 * r['share']:.0f}% of the agreeing replies" in readme
    assert f"In {sum(counts.values())} news stories" in readme


def test_experiment_15():
    full = (ROOT / "docs/results-exp15.md").read_text()       # checked by tests/test_copies.py
    assert "finds only 6 of 57 copies" in full and "found only 6 of the 57 copies" in PAPER


def test_experiment_16():
    full = (ROOT / "docs/results-exp16.md").read_text()       # checked by tests/test_external.py
    assert all(n in full for n in ("25.1%", "| Partially derived | 288 |", "| 177 | 6 | 0 |"))
    assert "106 of 423 derived stories (25.1%) and joined 6 of 177" in PAPER


def test_experiment_10():
    with open(ROOT / "results/exp10-main/early.csv") as file:
        rows = {(r["domain"], r["quality"], r["score"]): r for r in csv.DictReader(file)}
    ours, percent = "U, H_S, V", lambda r, k: f"{100 * float(r[k]):.1f}%"
    pair = lambda quality, score: [rows[d, quality, score] for d in ("cyber", "information")]
    line = lambda label, values: f"| {label} | {' | '.join(values)} |"
    same, worse = pair("same", ours), pair("worse", ours)
    lead = [f"{float(r['lead']):.1f} ({float(r['lead_low']):.1f} to {float(r['lead_high']):.1f}) {unit}"
            for r, unit in zip(same, ("minutes", "hours"))]
    for label, values in (
            ("Detected by volume", [percent(r, "detected") for r in pair("same", "N")]),
            ("Detected by origins", [percent(r, "detected") for r in same]),
            ("Missed by origins, of 2,000", [r["missed"] for r in same]),
            ("Detected by both, of 2,000", [r["both"] for r in same]),
            ("Lead of origins on these", lead),
            ("False alarms of origins", [percent(r, "false_alarms") for r in same]),
            ("The same, with more disguised copies", [percent(r, "false_alarms") for r in worse])):
        assert line(label, values) in PAPER
    other = rows["information", "limits of cyber", "N"]
    assert f"volume above all ({percent(other, 'false_alarms')} false alarms)" in PAPER
    assert f"rings in {percent(same[1], 'rings_3')} of the cases" in PAPER
    for checks in read("exp10-main/verdict.json")["gate 3"].values():
        assert list(checks.values()) == [True, True, True, False, False]


@pytest.mark.parametrize("name", ["README.md", "paper/paper.md", *(
    f"docs/{p.name}" for p in (ROOT / "docs").glob("*.md"))])
def test_links_lead_somewhere(name):
    import re
    path = ROOT / name
    for link in re.findall(r"\]\(([^)#]+)", path.read_text()):
        if not link.startswith("http"):
            assert (path.parent / link).exists(), link
