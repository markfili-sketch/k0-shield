"""Four stages, one command each: ingest, measure, context, prompt.

Reads local JSON files and never uses the network. Formats: docs/contracts.md.
"""

import argparse
import json
import sys
from pathlib import Path

from .ingest import ingest
from .pipeline import plain, report
from .prompt import build


def show(value):
    if value.value is None:
        return "missing"
    if isinstance(value.value, tuple):
        return ", ".join(f"{v:+.3g}" for v in value.value)
    if isinstance(value.value, dict):
        return str(sum(value.value.values()))
    return f"{value.value:.3g}" if isinstance(value.value, float) else str(value.value)


def language_filter(name):
    if name is None:
        return None
    try:
        from .language import load
    except ImportError as error:
        raise ValueError(f"the language filter is not installed: {error}") from error
    return load(name)


def parser():
    top = argparse.ArgumentParser(prog="k0-shield", description=__doc__)
    commands = top.add_subparsers(dest="command", required=True)

    def command(name, text):
        found = commands.add_parser(name, help=text, description=text)
        found.add_argument("file")
        return found
    first = command("ingest", "stage 1: turn raw messages into events")
    first.add_argument("--language", choices=("en", "it"),
                       help="use the experimental language filter; off by default")
    first.add_argument("--join-copies", action="store_true",
                       help="treat a post that repeats an earlier text as its copy; experimental, off by default")
    command("measure", "stage 2: print the six measures of every window").add_argument(
        "--json", action="store_true")
    context = command("context", "stage 3: what if part of a network checked origins")
    context.add_argument("--origins", type=int, default=1, help="distinct origins of the starters")
    context.add_argument("--json", action="store_true")
    command("prompt", "stage 4: print a careful prompt for an external assistant").add_argument(
        "--text", help="file with the untrusted text to examine")
    return top


def print_report(document):
    for w in document["windows"]:
        print(f"window {w['window'][0]} to {w['window'][1]}")
        for name, value in w["measures"].items():
            print(f"  {name:9} {show(value):>14}  {value.state:9} {value.note}".rstrip())
        print(f"  FIRST: {w['priority_action']['text']}")
    print("Independent does not mean true, and repeated does not mean false.")


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        data = json.loads(Path(args.file).read_text(encoding="utf-8"))
        if args.command == "ingest":
            print(json.dumps(ingest(data, language_filter(args.language), args.join_copies), indent=1))
        elif args.command == "context":
            from .context import context
            rows = context(data, args.origins)
            if args.json:
                print(json.dumps(rows, indent=1))
            else:
                print("A scenario of the threshold model, not a prediction.")
                for r in rows:
                    print(f"  checkers {r['checkers']:4.0%}  reached {r['reached']:4.0%}"
                          f"  (8 runs in 10: {r['low']:.0%} to {r['high']:.0%})")
        else:
            document = report(data)
            if args.command == "prompt":
                text = Path(args.text).read_text(encoding="utf-8") if args.text else ""
                last = document["windows"][-1]
                print(build(data["domain"], last["measures"], text))
            elif args.json:
                print(json.dumps(plain(document), indent=1))
            else:
                print_report(document)
    except (OSError, ValueError, TypeError, KeyError, ImportError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0
