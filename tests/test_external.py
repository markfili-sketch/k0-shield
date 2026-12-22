"""The rules of EXP-11 to EXP-13 on small invented cases. No outside data needed."""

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
