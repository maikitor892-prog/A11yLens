# Architecture

A11yLens is intentionally a small, offline-first command-line application. Its
first implementation has four layers.

## 1. Input handling

The CLI validates the supplied path and passes it to `scan_path`. A path can
be a single file or a directory. Directory scans include files ending in
`.html` and `.htm`, recursively and in sorted order.

Files are read as UTF-8. Invalid byte sequences are replaced so one malformed
file does not fail solely because of an encoding error.

## 2. HTML parsing

`_TreeParser` uses Python's standard-library `html.parser.HTMLParser` to build
a lightweight tree. Each node stores its tag, attributes, source line, and
children.

This is not a browser DOM. It does not execute scripts, load stylesheets,
resolve external resources, or reproduce every HTML tree-construction rule.
The parser is kept small so the package has no mandatory third-party runtime
dependencies.

## 3. Rule evaluation

`scan_html` walks the parsed nodes, builds an ID index, and evaluates the
current checks. Findings are represented by the immutable `Issue` model.

Each rule should:

- Have a stable, kebab-case rule ID.
- Explain the observed condition rather than claim full WCAG failure.
- Prefer avoiding a speculative finding when evidence is incomplete.
- Include a regression test for positive and negative cases.
- Be documented in [rules.md](rules.md), including important blind spots.

Accessible-name checks are deliberately approximate. A future complete
implementation should be evaluated against the relevant W3C specifications
and browser behaviour rather than expanding heuristics without validation.

## 4. Reporting

The CLI renders the same findings as:

- Human-readable terminal text.
- JSON objects with rule ID, message, file, line, and severity.
- SARIF 2.1.0 for compatible code-scanning systems.

Exit codes are stable for scripting: `0` means no error-level findings,
`1` means at least one error-level finding, and `2` means invalid input or
an input/output filesystem error.

## Testing strategy

Tests should cover three layers:

1. Rule behaviour, including examples that should and should not be reported.
2. File and directory handling, including source locations.
3. CLI output formats, error handling, and exit codes.

Run the suite locally with `pytest` and lint with `ruff check .`. The project
does not depend on a hosted CI service to run these checks.

## Non-goals of the static scanner

The static scanner does not certify WCAG conformance. It cannot reliably
evaluate rendered visibility, keyboard interaction, focus order, dynamic
updates, shadow DOM, embedded documents, or behaviour with assistive
technology. Those require browser-based and human testing.
