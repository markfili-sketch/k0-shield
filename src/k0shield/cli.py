"""Command line: k0-shield measure FILE. Reads a local JSON file and never uses the network."""

import argparse
import json
import sys
from pathlib import Path

from .provenance import Stream, parse
from .prompt import build


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("unknown file version: expected \"version\": 1")
    if not {"domain", "groups", "windows", "events"} <= set(data):
        raise ValueError("the file needs domain, groups, windows and events")
    return data


def measures(data):
    stream = Stream(parse(data["events"]), data["groups"])
    previous, out = None, []
    for window in data["windows"]:
        out.append((window, stream.measure(*window, previous=previous)))
        previous = window
    return out


def show(value):
    if value.value is None:
        return "missing"
    if isinstance(value.value, tuple):
        return ", ".join(f"{v:+.3g}" for v in value.value)
    return f"{value.value:.3g}" if isinstance(value.value, float) else str(value.value)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="k0-shield", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("measure", "print the six measures of every window"),
                       ("prompt", "print a careful prompt for an external assistant")):
        command = commands.add_parser(name, help=text)
        command.add_argument("file")
        if name == "measure":
            command.add_argument("--json", action="store_true")
        else:
            command.add_argument("--text", help="file with the untrusted text to examine")
    args = parser.parse_args(argv)
    try:
        data = load(args.file)
        results = measures(data)
        if args.command == "prompt":
            text = Path(args.text).read_text(encoding="utf-8") if args.text else ""
            print(build(data["domain"], results[-1][1], text))
            return 0
    except (OSError, ValueError, TypeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps([{"window": w, "measures": {k: vars(v) for k, v in m.items()}}
                          for w, m in results], indent=2))
        return 0
    for window, found in results:
        print(f"window {window[0]} to {window[1]}")
        for name, value in found.items():
            print(f"  {name:7} {show(value):>14}  {value.state:9} {value.note}".rstrip())
    print("Independent does not mean true, and repeated does not mean false.")
    return 0
