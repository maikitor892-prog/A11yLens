# Python API

A11yLens can be used as a command-line tool or imported into a Python project.
The API accepts HTML text or local filesystem paths and returns structured
`Issue` objects.

## Scan an HTML string

```python
from a11ylens import scan_html

issues = scan_html(
    '<html lang="en"><img src="logo.svg"></html>',
    filename="snippet.html",
)

for issue in issues:
    print(f"{issue.file}:{issue.line}: {issue.rule_id}: {issue.message}")
```

## Scan a file or directory

```python
from pathlib import Path
from a11ylens import scan_file, scan_path

file_issues = scan_file(Path("index.html"))
project_issues = scan_path(Path("./public"))
```

Directory scans recurse into files ending in `.html` and `.htm`. Results are
returned as a list of immutable `Issue` instances.

## Issue model

Each issue exposes:

- `rule_id`: stable identifier for the check.
- `message`: concise description of the observed condition.
- `file`: supplied filename or path.
- `line`: one-based source line.
- `severity`: currently `error` or `warning`.

Use `issue.to_dict()` to convert a finding into a JSON-compatible dictionary.

## Scope

The API has the same limitations as the CLI: it performs static heuristic
analysis of HTML. It does not render a page, execute JavaScript, calculate
computed CSS, or certify WCAG conformance. See [the rule reference](rules.md).
