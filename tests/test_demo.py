"""The page gives the same numbers as the Python code. Needs Node."""

import json
import random
import shutil
import subprocess
from itertools import combinations
from pathlib import Path

import pytest

from k0shield.episodes import GROUPS, damage, episode
from k0shield.provenance import Stream
from k0shield.threshold import neighbours, run

ROOT = Path(__file__).parents[1]
CORE = ROOT / "demo/src/core.js"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="Node is not installed")


def node(code, data):
    out = subprocess.run(["node", "-e", f"const c=require({json.dumps(str(CORE))});"
                          "const d=JSON.parse(require('fs').readFileSync(0));" + code],
                         input=json.dumps(data), capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_measures():
    cases = []
    for seed in range(60):
        events = damage(episode(seed, ("campaign", "echo", "quiet")[seed % 3]), seed, lost=seed % 5 / 4)
        cases.append([{"id": e.id, "time": e.time, "group": e.group, "parent": e.parent}
                      for e in events])
    found = node("console.log(JSON.stringify(d.cases.map(e=>c.measure(e,d.groups,20,60,[0,20]))))",
                 {"cases": cases, "groups": GROUPS})
    for seed, js in enumerate(found):
        events = damage(episode(seed, ("campaign", "echo", "quiet")[seed % 3]), seed, lost=seed % 5 / 4)
        py = Stream(events, GROUPS).measure(20, 60, previous=(0, 20))
        assert set(js) == set(py)
        for name, value in py.items():
            assert js[name]["state"] == value.state, name
            wanted = list(value.value) if isinstance(value.value, tuple) else value.value
            assert js[name]["value"] == pytest.approx(wanted) if wanted is not None else (
                js[name]["value"] is None)


def test_spreading_with_checkers():
    cases, wanted = [], []
    for seed in range(200):
        rng = random.Random(seed)
        n = rng.randint(5, 25)
        edges = [e for e in combinations(range(n), 2) if rng.random() < 0.3]
        starters, k = rng.sample(range(n), rng.randint(1, 5)), rng.randint(1, 3)
        origins = {s: rng.randrange(3) for s in starters}
        checkers = [i for i in range(n) if rng.random() < 0.5]
        cases.append([n, edges, starters, k, origins, checkers])
        wanted.append(run(neighbours(n, edges), starters, k, origins, checkers))
    assert node("console.log(JSON.stringify(d.map(([n,e,s,k,o,q])=>"
                "c.spread(c.links(n,e),s,k,o,new Set(q)))))", cases) == wanted


def test_page_is_current_and_offline():
    subprocess.run(["python", "demo/build.py", "--check"], cwd=ROOT, check=True)
    page = (ROOT / "demo/index.html").read_text()
    assert "default-src 'none'" in page
    for word in ("fetch(", "XMLHttpRequest", "WebSocket", "@import", "src=\"http", "localStorage"):
        assert word not in page
