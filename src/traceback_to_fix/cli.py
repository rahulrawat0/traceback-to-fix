"""Command-line interface: traceback-to-fix."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import explain


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="traceback-to-fix",
        description="Paste a Python, JavaScript/Node or Git error and get a "
        "plain-English cause plus a step-by-step fix. Offline, no API key.",
        epilog='Example: traceback-to-fix "ModuleNotFoundError: No module named \'requests\'"',
    )
    parser.add_argument("error", nargs="*", help="The error text. Omit to read from stdin.")
    parser.add_argument("-f", "--file", help="Read the error text from a file.")
    parser.add_argument(
        "-l",
        "--language",
        default="auto",
        choices=["auto", "python", "javascript", "git"],
        help="Force a language instead of auto-detecting (default: auto).",
    )
    parser.add_argument("--json", action="store_true", help="Print the explanation as JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.file:
        try:
            text = Path(args.file).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"traceback-to-fix: cannot read {args.file}: {exc}", file=sys.stderr)
            return 2
    elif args.error:
        text = " ".join(args.error)
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        build_parser().print_help()
        return 2

    result = explain(text, language=args.language)
    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(result.to_text())
    return 0 if result.matched else 1


if __name__ == "__main__":
    raise SystemExit(main())
