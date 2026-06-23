from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .render import render_json, render_markdown, render_text
from .scanner import scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repoready",
        description="Score whether a repository is ready for an open-source launch.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Repository path to scan.")
    parser.add_argument(
        "--format",
        choices=["text", "markdown", "json"],
        default="text",
        help="Output format.",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Write the report to a file instead of stdout.",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=0,
        help="Exit with status 2 when the percentage score is below this threshold.",
    )
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Exit with status 2 when any failing checks are present.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        report = scan_repository(args.path)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"repoready: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        output = render_json(report)
    elif args.format == "markdown":
        output = render_markdown(report)
    else:
        output = render_text(report)

    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
    else:
        print(output)

    if args.min_score and report.percentage < args.min_score:
        return 2
    if args.fail_on_findings and any(finding.severity == "fail" for finding in report.findings):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

