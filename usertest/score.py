"""Compares the two groups. python usertest/score.py FOLDER, with one saved file per participant.

The rule is fixed in docs/protocol-usertest.md. Answers of simulated participants are a rehearsal:
they are never mixed with those of people and never get a verdict.
"""

import json
import random
import sys
from pathlib import Path

CASES = {c["id"]: c["answer"] for c in json.loads(
    (Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))["cases"]}
ENOUGH = 25          # participants per group, from the protocol
SHUFFLES = 10000


def person(result):
    """Shares of right answers of one participant."""
    if result.get("version") != 1 or result.get("group") not in ("A", "B"):
        raise ValueError("this is not a file saved by the test")
    answers = {a["case"]: a for a in result["answers"]}
    if set(answers) != set(CASES) or len(result["answers"]) != len(CASES):
        raise ValueError("the test was not finished")
    share = lambda right: sum(map(right, answers.items())) / len(CASES)
    echo = [answers[c]["origins"] == "many" for c, right in CASES.items() if right == "one"]
    return {"origins": share(lambda i: i[1]["origins"] == CASES[i[0]]),
            "echo taken for many sources": sum(echo) / len(echo),
            "checks first": share(lambda i: i[1]["action"] == "verify"),
            "thinks it is proof": share(lambda i: i[1]["proof"] == "yes")}


def mean(values):
    return sum(values) / len(values)


def compare(a, b, seed=1):
    """Difference B - A, 95% bootstrap interval and two-sided permutation test."""
    rng, difference = random.Random(seed), mean(b) - mean(a)
    draws = sorted(mean(rng.choices(b, k=len(b))) - mean(rng.choices(a, k=len(a)))
                   for _ in range(SHUFFLES))
    everybody, extreme = a + b, 0
    for _ in range(SHUFFLES):
        rng.shuffle(everybody)
        extreme += abs(mean(everybody[len(a):]) - mean(everybody[:len(a)])) >= abs(difference) - 1e-12
    return {"A": mean(a), "B": mean(b), "difference": difference,
            "low": draws[int(0.025 * SHUFFLES)], "high": draws[int(0.975 * SHUFFLES)],
            "p": (extreme + 1) / (SHUFFLES + 1)}


def score(results):
    kinds = {r.get("participant") for r in results}
    if kinds not in ({"person"}, {"simulated"}):
        raise ValueError("people and simulated participants must stay apart")
    groups = {"A": [], "B": []}
    for r in results:
        groups[r["group"]].append(person(r))
    sizes = {g: len(p) for g, p in groups.items()}
    if not min(sizes.values()):
        raise ValueError("both groups need participants")
    table = {name: compare([p[name] for p in groups["A"]], [p[name] for p in groups["B"]])
             for name in groups["A"][0]}
    main = table["origins"]
    if kinds == {"simulated"}:
        verdict = "rehearsal with simulated participants: it says nothing about people"
    elif min(sizes.values()) < ENOUGH:
        verdict = f"too few participants for a conclusion: the protocol asks for {ENOUGH} per group"
    elif main["low"] > 0 and main["p"] < 0.05 and table["thinks it is proof"]["low"] <= 0:
        verdict = "the summary helped to recognise the sources in these six cases"
    else:
        verdict = "no benefit shown"
    return {"participants": sizes, "kind": kinds.pop(), "measures": table, "verdict": verdict}


def main():
    folder = Path(sys.argv[1])
    try:
        found = score([json.loads(p.read_text(encoding="utf-8"))
                       for p in sorted(folder.glob("answers-*.json"))])
    except ValueError as error:
        sys.exit(f"error: {error}")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main()
