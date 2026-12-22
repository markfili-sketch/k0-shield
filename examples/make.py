"""Writes the two example files. All events are invented. python examples/make.py"""

import json
from pathlib import Path

HERE = Path(__file__).parent


def save(name, domain, groups, windows, events):
    (HERE / name).write_text(json.dumps(
        {"version": 1, "domain": domain, "note": "Synthetic data", "groups": groups,
         "windows": windows, "events": events}, indent=1) + "\n")


def emails():
    """Four departments. First hour: one warning forwarded 100 times. Second: ten receivers."""
    groups = ["Accounts", "Sales", "Support", "Warehouse"]
    events = [{"id": "e0", "time": 0, "group": groups[0], "parent": None}]
    events += [{"id": f"e{i}", "time": round(i * 0.55, 2), "group": groups[i % 4],
                "parent": f"e{(i - 1) // 3}"} for i in range(1, 100)]
    events += [{"id": f"r{i}", "time": 62 + i, "group": groups[i % 4], "parent": None}
               for i in range(10)]
    save("emails.json", "cyber", groups, [[0, 60], [60, 120]], events)


def news():
    """Three communities repeat a claim. Part of the chains cannot be traced."""
    groups = ["Forum", "Group chat", "Neighbours"]
    events = [{"id": "article", "time": 0, "group": "Forum", "parent": None, "origin": "press note"},
              {"id": "blog", "time": 3, "group": "Neighbours", "parent": None, "origin": "press note"},
              {"id": "witness", "time": 5, "group": "Group chat", "parent": None}]
    for i in range(1, 38):
        parent = "unknown" if i % 5 == 0 else ("article", "blog", "witness")[i % 3] if i % 2 else f"m{i - 1}" if i > 1 else "article"
        events.append({"id": f"m{i}", "time": 5 + i, "group": groups[i % 3], "parent": parent})
    save("news.json", "information", groups, [[0, 25], [25, 50]], events)


if __name__ == "__main__":
    emails()
    news()
