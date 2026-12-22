"""Builds demo/index.html, one file that opens without internet. python demo/build.py [--check]"""

import json
import re
import sys
from pathlib import Path

import numpy as np

from k0shield.networks import grouped
from k0shield.prompt import ACTIONS, NAMES, TEMPLATE

HERE = Path(__file__).parent
SEED = 3


def network(share):
    """One network with starters in group A and the two orders in which people check."""
    net = grouped(SEED, share)
    rng, groups = np.random.default_rng([SEED, 3]), net.groups
    starters = sorted(rng.choice(50, 5, replace=False).tolist())
    luck, cross = rng.random(net.n), [0] * net.n
    for i, j in net.edges:
        if groups[i] != groups[j]:
            cross[i] += 1
            cross[j] += 1
    return {"edges": net.edges, "starters": starters,
            "random": np.argsort(luck).tolist(), "bridges": np.lexsort((luck, -np.array(cross))).tolist()}


def logo():
    text = (HERE.parent / "assets/logo/logo-light.svg").read_text()
    return (text.replace('fill="none" stroke="#1B1F3B"', 'fill="none" class="line"')
            .replace('fill="#1B1F3B"', 'class="ink"')
            .replace("#0E8C8E", "var(--accent)").replace("#B9BED6", "var(--line)").strip())


def page():
    data = {"nets": {str(round(100 * s)): network(s) for s in (0.10, 0.20, 0.50)},
            "names": list(NAMES.items()), "template": TEMPLATE, "actions": ACTIONS}
    code = "\n".join([(HERE / "src/core.js").read_text(),
                      "const DATA = " + json.dumps(data, separators=(",", ":")) + ";",
                      (HERE / "src/app.js").read_text()])
    if re.search("</script", code, re.I):
        raise ValueError("the code would close its own element")
    parts = {"/*STYLE*/": (HERE / "src/style.css").read_text(), "<!--LOGO-->": logo(),
             "/*SCRIPT*/": code}
    text = (HERE / "src/page.html").read_text()
    for mark, part in parts.items():
        text = text.replace(mark, part.strip())
    return text


if __name__ == "__main__":
    built, target = page(), HERE / "index.html"
    if "--check" in sys.argv:
        sys.exit(0 if target.read_text() == built else "demo/index.html is out of date")
    target.write_text(built)
    print(f"demo/index.html, {len(built) // 1024} KiB")
