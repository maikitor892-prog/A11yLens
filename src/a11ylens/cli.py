"""Command-line interface for A11yLens."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .models import Issue
from .scanner import scan_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="a11ylens",
        description="Scan local HTML files for common accessibility issues.",
    )
    parser.add_argument("path", nargs="?", default=".", help="HTML file or directory to scan")
    parser.add_argument(
        "--format", choices=("text", "json", "sarif"), default="text",
        help="Report format (SARIF can be uploaded to compatible code-scanning tools)",
    )
    parser.add_argument("--output", help="Write the report to a file")
    parser.add_argument("--quiet", action="store_true", help="Only return an exit code")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _render_sarif(issues: list[Issue]) -> str:
    rule_ids = sorted({issue.rule_id for issue in issues})
    rules = [
        {
            "id": rule_id,
            "shortDescription": {"text": rule_id.replace("-", " ").capitalize()},
        }
        for rule_id in rule_ids
    ]
    rule_indexes = {rule_id: index for index, rule_id in enumerate(rule_ids)}
    results = [
        {
            "ruleId": issue.rule_id,
            "ruleIndex": rule_indexes[issue.rule_id],
            "level": "warning" if issue.severity == "warning" else "error",
            "message": {"text": issue.message},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": issue.file},
                        "region": {"startLine": issue.line},
                    }
                }
            ],
        }
        for issue in issues
    ]
    report = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "A11yLens",
                        "version": __version__,
                        "informationUri": "https://github.com/maikitor892-prog/A11yLens",
                        "rules": rules,
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(report, indent=2)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    target = Path(args.path)
    if not target.exists():
        print(f"Error: path does not exist: {target}", file=sys.stderr)
        return 2
    if not target.is_file() and not target.is_dir():
        print(f"Error: not a file or directory: {target}", file=sys.stderr)
        return 2

    try:
        issues = scan_path(target)
    except OSError as exc:
        print(f"Error: could not read input: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        report = json.dumps([issue.to_dict() for issue in issues], indent=2)
    elif args.format == "sarif":
        report = _render_sarif(issues)
    elif not issues:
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
        try:
            Path(args.output).write_text(report + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"Error: could not write report: {exc}", file=sys.stderr)
            return 2
    elif not args.quiet:
        print(report)

    return 1 if any(issue.severity == "error" for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
