"""Command line: agent-dispatch-verify verify tasks.json --root out/"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .report import to_json, to_markdown, to_text
from .spec import load_spec
from .verify import delivery_rate, verify_round


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-dispatch-verify")
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("verify", help="verify a dispatch round against files")
    v.add_argument("spec", help="task spec JSON")
    v.add_argument("--root", default=".", help="directory holding output files")
    v.add_argument("--report", help="write a Markdown report here")
    v.add_argument("--json", dest="json_path", help="write a JSON report here")
    v.add_argument("--require", type=float, default=None,
                   help="exit non-zero below this delivery-rate percent")
    args = parser.parse_args(argv)

    round_ = load_spec(args.spec)
    results = verify_round(round_, args.root)
    print(to_text(results))
    if args.report:
        Path(args.report).write_text(to_markdown(round_.name, results), encoding="utf-8")
    if args.json_path:
        Path(args.json_path).write_text(to_json(round_.name, results), encoding="utf-8")
    _, _, pct = delivery_rate(results)
    if args.require is not None and pct < args.require:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
