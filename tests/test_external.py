"""The rules of EXP-11 to EXP-13 on small invented cases. No outside data needed."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "experiments"))

import numpy as np  # noqa: E402
from external_run import (choose, isbn13, names_in, near_copies, pieces, plain,  # noqa: E402
                          same_catalogue, tweet_text)


def test_tweet_text_drops_links_and_leading_names():
    assert tweet_text("@a @b It is &lt;true&gt; http://t.co/x, says @c") == "It is <true> says @c"


def test_near_copies_agree_with_a_direct_count():
    rng = np.random.default_rng(3)
    base = "".join(rng.choice(list("abcdef"), 60))
    texts = [base, base[:50] + "xxxxxxxxxx", base[5:], "".join(rng.choice(list("ghijk"), 60)), base]
    direct = {(i, j) for i in range(5) for j in range(i + 1, 5)
              if len(pieces(texts[i]) & pieces(texts[j])) >= .6 * len(pieces(texts[i]) | pieces(texts[j]))}
    assert set(near_copies(texts, (.4, .6))[.6]) == direct and (0, 4) in direct


def test_plain_keeps_chinese_and_removes_names():
    assert plain("求转！@someone 小区 http://t.cn/abc 123") == "求转小区123"


def test_names_do_not_depend_on_order():
    assert names_in("Rogers, David F.") == names_in("David Rogers") == names_in("ROGERS, DAVID F. (Author)")
    assert names_in("O'Leary, Tim") == {"oleary", "tim"}
    assert isbn13("0306406152") == "9780306406157"


def test_origins_can_reverse_a_vote():
    right, wrong = frozenset({"ada"}), frozenset({"bob"})
    listed = {f"b{i}": {s: ("same", wrong) for s in "xyz"} | {"p": (f"p{i}", right), "q": (f"q{i}", right)}
              for i in range(10)}
    alone = {s: s for s in "xyzpq"}
    origin = same_catalogue(listed, 10, .8)
    assert len(set(origin.values())) == 3
    assert choose(listed["b0"], right, alone) == 0 and choose(listed["b0"], right, origin) == 1
    assert choose({"p": ("", right), "x": ("", wrong)}, right, alone) == .5


def test_results_page_matches_the_saved_results():
    root = Path(__file__).parents[1]
    page = (root / "docs/results-external.md").read_text(encoding="utf-8")
    load = lambda n: json.loads((root / f"results/exp{n}-main/analysis.json").read_text())
    row = lambda *cells: "| " + " | ".join(cells) + " |" in page
    percent = lambda v: f"{100 * v:.1f}%"
    a = load(11)["main"]
    assert a["replies"] == 4186
    for name, arm in (("Same words, no grammar", "words"), ("Small trained classifier", "trained"),
                      ("**Rules with spaCy**", "rules")):
        cells = [percent(a[arm][k]) for k in ("false origins", "upper end", "confirmations found", "precision",
                                              "denials counted as confirmations")]
        assert row(name, *([f"**{c}**" for c in cells] if arm == "rules" else cells)), name
    b = load(12)
    for name, key in (("Identical text", "identical text"), ("80% of the pieces", "similarity 0.8"),
                      ("60% of the pieces (main)", "similarity 0.6"), ("40% of the pieces", "similarity 0.4")):
        r = b[key]
        cells = [name, f"{r['recorded origins']:,}", f"{r['different texts']:,}",
                 percent(r["false origins, share of recorded origins"]), f"{r['largest groups'][0]:,}"]
        assert row(*([f"**{c}**" for c in cells] if key.endswith("0.6") else cells)), cells
    c = load(13)["10 books in common, 0.8 the same"]
    cells = [f"{100 * c[k]['counting origins (U)'] + 1e-9:.1f}%" for k in ("test books", "development books")]
    assert row("**Most origins ($U$)**", *(f"**{v}**" for v in cells))


def test_exp14_page_and_rules():
    from exp14_run import auc, count, kinds, site
    assert auc(np.array([2., 1, 1, 0]), np.array([True, True, False, False])) == .875
    assert kinds({"evidentiality": "witnessed, url-given"}) == {"witnessed", "url-given"}
    link = lambda u: {"entities": {"urls": [{"expanded_url": u}]}}
    assert site(link("http://www.example.org/a")) == "example.org" and site(link("http://bit.ly/x")) is None
    story = {"first": [("1", {"witnessed"}, None), ("2", {"url-given"}, "a.org"), ("3", {"url-given"}, "a.org"),
                       ("4", {"source-quoted"}, None)], "agreed": [set()]}
    assert count(story) == {"messages": 5, "first tweets": 4, "origins": 2, "own evidence": 1, "open": 1}
    root = Path(__file__).parents[1]
    page = (root / "docs/results-exp14.md").read_text(encoding="utf-8")
    r = json.loads((root / "results/exp14-main/analysis.json").read_text())
    known, a = r["stories with an outcome"], r["auc"]
    low, high = r["auc of origins, interval"]
    for text in (f"{r['share']:.0%}** ({r['agreeing replies with evidence']} of {r['replies that agree']}, "
                 f"interval {r['share_low']:.0%} to {r['share_high']:.0%})",
                 f"AUC {a['origins']:.2f}, interval {low:.2f} to {high:.2f}",
                 f"First tweets {a['first tweets']:.2f}, all supporting messages {a['messages']:.2f}",
                 f"{known['true']} true and {known['false']} false stories"):
        assert text in page, text


def test_exp16_page_and_summary():
    root = Path(__file__).parents[1]
    page = (root / "docs/results-exp16.md").read_text(encoding="utf-8")
    r = json.loads((root / "results/exp16-main/analysis.json").read_text())
    new, old = r["rules"]["shorter text only (main)"], r["rules"]["all pieces (EXP-15)"]
    for k in ("wholly derived", "partially derived"):
        assert f"| {k.capitalize()} | {r['labels'][k]} | {new['joined'][k]} | {old['joined'][k]} |" in page
    assert f"| 177 | {new['joined']['not derived']} | {old['joined']['not derived']} |" in page
    share = r["pairs with the right number of origins"]
    for v in (new["copies found, share"], new["independent joined, share"], new["independent joined, upper end"],
              *(share[k] for k in ("never join", "always join", "shorter text only (main)"))):
        assert f"{100 * v:.1f}%" in page
    assert list(r["conditions"].values()) == [True, False, False]
    summary = (root / "docs/external-summary.md").read_text(encoding="utf-8")
    assert f"{sum(new['joined'][k] for k in ('wholly derived', 'partially derived'))} of 423" in summary
