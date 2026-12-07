"""Command-line interface for A11yLens."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .scanner import scan_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="a11ylens",
        description="Scan local HTML files for common accessibility issues.",
    )
    parser.add_argument("path", nargs="?", default=".", help="HTML file or directory to scan")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Report format")
    parser.add_argument("--output", help="Write the report to a file")
    parser.add_argument("--quiet", action="store_true", help="Only return an exit code")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    target = Path(args.path)
    if not target.exists():
        print(f"Error: path does not exist: {target}", file=sys.stderr)
        return 2
    if not target.is_file() and not target.is_dir():
        print(f"Error: not a file or directory: {target}", file=sys.stderr)
        return 2

    issues = scan_path(target)
    if args.format == "json":
        report = json.dumps([issue.to_dict() for issue in issues], indent=2)
    else:
        if not issues:
            report = "A11yLens: no issues found."
        else:
            lines = [f"A11yLens: {len(issues)} issue(s) found."]
            for issue in issues:
                lines.append(
                    f"{issue.file}:{issue.line}: {issue.severity}: "
                    f"{issue.rule_id}: {issue.message}"
                )
            report = "\n".join(lines)

    if args.output:
        Path(args.output).write_text(report + "\n", encoding="utf-8")
    elif not args.quiet:
        print(report)

    return 1 if any(issue.severity == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
