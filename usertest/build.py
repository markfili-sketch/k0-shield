"""Builds usertest/index.html, a ten-minute test that works without internet.

python usertest/build.py [--check]
python usertest/build.py --text A|B [en|it]    the same test as plain text, for a rehearsal
"""

import json
import sys
from pathlib import Path

from k0shield.pipeline import priority_action
from k0shield.provenance import Stream, parse

HERE = Path(__file__).parent
DATA = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
ANSWERS = ("one", "few", "many", "unknown")


def case(raw):
    """The records as both groups see them, and the panel that only group B sees."""
    events = [{"id": str(i), "time": t, "group": raw["groups"][g], "parent": p}
              | ({"origin": s} if s else {})
              for i, (t, g, p, s) in enumerate(raw["records"], 1)]
    stream = Stream(parse(events), raw["groups"])
    m = stream.measure(0, 1000)
    return {"id": raw["id"], "domain": raw["domain"], "claim": raw["claim"], "answer": raw["answer"],
            "records": [{"id": e["id"], "time": e["time"], "group": e["group"], "parent": e["parent"],
                         "source": e.get("origin")} for e in events],
            "panel": {"N": m["N"].value, "U": m["U"].value, "low": m["U_low"].value,
                      "high": m["U_high"].value, "traced": round(100 * m["traced"].value),
                      "contact": priority_action(stream, stream.window(0, 1000))["contact"]}}


def content():
    return {"text": DATA["text"], "cases": [case(c) for c in DATA["cases"]]}


def fill(text, **values):
    for name, value in values.items():
        text = text.replace("{" + name + "}", str(value))
    return text


def came(r, t):
    if r["parent"] is None:
        return fill(t["source"], name=r["source"]) if r["source"] else t["direct"]
    return t["lost"] if r["parent"] == "unknown" else fill(t["copy"], id=r["parent"])


def panel(p, t):
    contact = [fill(t["contact2"], a=p["contact"][0], b=p["contact"][1]) if len(p["contact"]) == 2
               else fill(t["contact1"], a=p["contact"][0])]
    return [fill(t["panelN"], n=p["N"]), fill(t["panelU"], u=p["U"], low=p["low"], high=p["high"]),
            fill(t["panelTraced"], share=p["traced"]), *contact, t["panelNote"]]


def plain(group, language="en"):
    data = content()
    t, out = data["text"][language], []
    out += [t["title"], t["intro"], t["task"], ""]
    for number, c in enumerate(data["cases"], 1):
        out += [f"== {t['case']} {number} (id: {c['id']})", f"{t['claim']}: {c['claim'][language]}"]
        out += [f"  #{r['id']}  {r['time']} min  {r['group']}  {came(r, t)}" for r in c["records"]]
        if group == "B":
            out += [t["panelTitle"], *(f"  - {line}" for line in panel(c["panel"], t))]
        for q in ("origins", "action", "proof"):
            out.append(f"{t['questions'][q]['ask']}")
            out += [f"    {key}: {label}" for key, label in t["questions"][q]["options"].items()]
        out += [t["sure"], ""]
    return "\n".join(out)


def page():
    script = (HERE / "src/test.js").read_text(encoding="utf-8")
    data = json.dumps(content(), ensure_ascii=False, separators=(",", ":"))
    if "</" in data or "</script" in script:
        raise ValueError("the code would close its own element")
    return (HERE / "src/page.html").read_text(encoding="utf-8").replace(
        "/*STYLE*/", (HERE.parent / "demo/src/style.css").read_text(encoding="utf-8").strip()).replace(
        "/*SCRIPT*/", f"const DATA = {data};\n{script.strip()}")


if __name__ == "__main__":
    target = HERE / "index.html"
    if "--text" in sys.argv:
        print(plain(*sys.argv[sys.argv.index("--text") + 1:]))
    elif "--check" in sys.argv:
        sys.exit(0 if target.read_text(encoding="utf-8") == page() else "usertest/index.html is out of date")
    else:
        target.write_text(page(), encoding="utf-8")
