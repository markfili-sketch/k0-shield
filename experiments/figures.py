"""Figures from the saved results. python experiments/figures.py"""

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).parents[1]
TEAL, WARM, VIOLET, INK, SOFT, GRID = "#009294", "#C2571A", "#6B62C9", "#1B1F3B", "#5D6280", "#E3E5EE"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": INK,
                     "axes.edgecolor": GRID, "axes.labelcolor": SOFT, "xtick.color": SOFT,
                     "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "axes.axisbelow": True,
                     "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def save(figure, name):
    figure.savefig(ROOT / "figures" / name, dpi=180, metadata={"Software": None})
    plt.close(figure)


def table(path):
    with open(ROOT / "results" / path) as file:
        return list(csv.DictReader(file))


def prediction():
    data = json.loads((ROOT / "results/exp1-main/analysis.json").read_text())
    main = data["same family"]["cascade_k2s3"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.2, 3.5), layout="constrained")
    names = [("B0", "Average only"), ("K0 only", "K-theory only"), ("B1", "Cross ties and degrees"),
             ("B2", "All classic measures"), ("B3", "Classic and K-theory")]
    values = [main["mae"][k] for k, _ in names]
    left.barh([n for _, n in names], values, height=0.55,
              color=[WARM if "K0" in k or k == "B3" else TEAL for k, _ in names])
    for i, v in enumerate(values):
        left.text(v + 0.4, i, f"{v:.2f}", va="center")
    left.invert_yaxis()
    left.grid(axis="y", visible=False)
    left.set(title="Mean error on 1,500 new networks", xlabel="Points", xlim=(0, 25))
    rows = [("Main family", main)] + [(f"Family “{k}”", v) for k, v in data["other families"].items()]
    for i, (_, r) in enumerate(rows):
        g = r["B2 to B3"]
        right.plot([g["low"], g["high"]], [i, i], color=TEAL, lw=2)
        right.plot(g["gain"], i, "o", color=TEAL, ms=8)
    right.axvline(0, color=SOFT, lw=1)
    right.axvline(1, color=INK, lw=1, ls="--")
    right.text(0.98, -0.45, "useful above 1", ha="right", va="center", color=SOFT)
    right.set_yticks(range(len(rows)), [n for n, _ in rows])
    right.set(title="Error removed by K-theory", xlabel="Points, 95% interval", xlim=(-0.3, 1.2),
              ylim=(3.5, -0.8))
    right.grid(axis="y", visible=False)
    save(figure, "exp1.png")


def provenance():
    rows = [r for r in table("exp2-main/detection.csv") if r["limits_from"] == "clean data"]
    figure, axes = plt.subplots(1, 2, figsize=(9.2, 3.5), layout="constrained", sharey=True)
    pick = lambda score, damage: [r for r in rows if r["score"] == score and float(
        r["false_origin" if damage == "lost" else "lost"]) == 0]
    for axis, damage, title in ((axes[0], "lost", "Origins lost: the rule goes quiet"),
                                (axes[1], "false_origin", "False origins: the rule rings for echoes")):
        chosen = pick("U", damage)
        x = [100 * float(r[damage]) for r in chosen]
        for key, colour, name in (("detected", TEAL, "Campaigns detected"),
                                  ("echo", WARM, "Echoes that ring")):
            axis.plot(x, [100 * float(r[key]) for r in chosen], "o-", color=colour, lw=2, ms=6,
                      label=name, clip_on=False)
        axis.set(title=title, ylim=(0, 100), xlim=(0, max(x)),
                 xlabel="Events with unknown origin (%)" if damage == "lost" else
                 "Copies that look like originals (%)")
    axes[0].set_ylabel("Episodes with an alarm (%)")
    axes[0].legend(frameon=False, loc="center left")
    save(figure, "exp2.png")


def checkers():
    rows = table("exp3-main/curves.csv")
    figure, axes = plt.subplots(1, 3, figsize=(9.2, 3.6), layout="constrained", sharey=True)
    lines = (("random", "1", TEAL, "One origin, random checkers"),
             ("bridges", "1", WARM, "One origin, bridges first"),
             ("random", "2", VIOLET, "Two origins, random checkers"))
    for axis, share in zip(axes, ("0.1", "0.2", "0.5")):
        for place, origins, colour, name in lines:
            part = [r for r in rows if (r["cross_share"], r["checkers"], r["origins"])
                    == (share, place, origins)]
            axis.plot([100 * float(r["checking"]) for r in part],
                      [float(r["cascades"]) for r in part], "o-", color=colour, lw=2, ms=5,
                      label=name, clip_on=False)
        axis.set(title=f"{100 * float(share):.0f}% ties between groups", ylim=(0, 100), xlim=(0, 100),
                 xlabel="People who check (%)")
    axes[0].set_ylabel("Cascades (%)")
    figure.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=3, frameon=False)
    save(figure, "exp3.png")


def early():
    rows = {(r["domain"], r["quality"], r["score"]): r for r in table("exp10-main/early.csv")}
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.2, 3.5), layout="constrained")
    ours, places = "U, H_S, V", (("cyber", "Emails"), ("information", "News"))
    for axis, title, bars in (
            (left, "Real confirmations detected", (("N", "same", VIOLET, "Volume"),
                                                   (ours, "same", TEAL, "Origins"))),
            (right, "False alarms of the origin rule (5% allowed)", ((ours, "same", TEAL, "Records as in the tuning"),
                                                        (ours, "worse", WARM, "More disguised copies")))):
        key = "detected" if axis is left else "false_alarms"
        for j, (score, quality, colour, name) in enumerate(bars):
            values = [100 * float(rows[d, quality, score][key]) for d, _ in places]
            spots = [i + (j - 0.5) * 0.36 for i in range(2)]
            axis.bar(spots, values, width=0.33, color=colour, label=name)
            for x, v in zip(spots, values):
                axis.text(x, v + (1.5 if axis is left else 0.6), f"{v:.1f}", ha="center")
        axis.set_xticks(range(2), [n for _, n in places])
        axis.set(title=title, ylim=(0, 119 if axis is left else 40))
        axis.grid(axis="x", visible=False)
        axis.legend(frameon=False, loc="upper right" if axis is left else "upper left",
                    ncols=2 if axis is left else 1)
    left.set_ylabel("Episodes (%)")
    save(figure, "exp10.png")


def networks():
    rows = [r for r in table("exp7-main/followup.csv") if r["cross_share"] == "0.2"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.2, 3.8), layout="constrained")
    for net, mix, order, colour, style, name in (
            ("lattice", "same", "random", TEAL, "o-", "Equal people (EXP-3)"),
            ("uneven", "strong", "random", WARM, "s-", "Unequal ties and thresholds"),
            ("uneven", "strong", "most ties first", VIOLET, "D-", "The same, best connected check first")):
        part = [r for r in rows if (r["network"], r["thresholds"], r["order"]) == (net, mix, order)]
        left.plot([float(r["checkers"]) for r in part], [float(r["mean reached"]) for r in part],
                  style, color=colour, lw=2, ms=6, label=name, clip_on=False)
    left.set(title="Echo among people who do not check", ylim=(0, 100), xlim=(0, 90),
             xlabel="People who check (%)", ylabel="Reached among the others (%)")
    left.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncols=1)
    data = json.loads((ROOT / "results/exp9-main/analysis.json").read_text())
    lines = [("Mutual, equal ties (EXP-1)", json.loads((ROOT / "results/exp1-main/analysis.json")
                                                .read_text())["same family"]["cascade_k2s3"])]
    lines += [(name, data[k]["same family"]["cascade_k2s3"])
              for name, k in (("Directed", "directed"), ("Mutual, unequal ties", "uneven"))]
    for i, (_, r) in enumerate(lines):
        g = r["B2 to B3"]
        right.plot([g["low"], g["high"]], [i, i], color=TEAL, lw=2)
        right.plot(g["gain"], i, "o", color=TEAL, ms=8)
        right.text(0.16, i, f"{g['gain']:.2f}".replace("-", "\N{MINUS SIGN}"), va="center")
    right.axvline(0, color=SOFT, lw=1)
    right.axvline(1, color=INK, lw=1, ls="--")
    right.text(0.98, -0.45, "useful above 1", ha="right", va="center", color=SOFT)
    right.set_yticks(range(3), [n for n, _ in lines])
    right.set(title="Error removed by K-theory", xlabel="Points, 95% interval", xlim=(-0.3, 1.2),
              ylim=(2.5, -0.8))
    right.grid(axis="y", visible=False)
    save(figure, "networks.png")


if __name__ == "__main__":
    prediction()
    provenance()
    checkers()
    early()
    networks()
