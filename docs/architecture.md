# Architecture

A11yLens is an offline-first command-line application with no mandatory
third-party runtime dependencies.

## Input handling

The CLI validates the supplied path and passes it to `scan_path`. A path can
be a single file or a directory. Directory scans include files ending in
`.html` and `.htm`, recursively and in sorted order. Files are read as UTF-8;
invalid byte sequences are replaced so a malformed file does not fail solely
because of its encoding.

## HTML parsing

`_TreeParser` uses Python's standard-library `html.parser.HTMLParser` to build
a lightweight tree. Each node stores its tag, attributes, source line, and
children. The parser handles void elements, common optional closing tags, and
a limited set of implicit paragraph closures.

This is not a browser DOM. It does not execute scripts, load stylesheets,
resolve external resources, or reproduce every HTML tree-construction rule.
The parser is kept small so the package has no mandatory third-party runtime
dependencies.

## Rule evaluation

`scan_html` walks the parsed nodes, builds an ID index, and evaluates the
current checks. Findings are represented by the immutable `Issue` model.

Each rule should:

- Have a stable, kebab-case rule ID.
- Explain the observed condition rather than claim full WCAG failure.
- Prefer avoiding a speculative finding when evidence is incomplete.
- Include regression tests for positive and negative cases.
- Be documented in [rules.md](rules.md), including important blind spots.

Accessible-name checks are deliberately approximate. A complete implementation
would need validation against the relevant W3C specifications and browser
behaviour, not simply more heuristics.

## Reporting

The CLI renders the same findings as human-readable terminal text, JSON, or
SARIF 2.1.0. Exit codes are stable for scripting: `0` means no error-level
findings, `1` means at least one error-level finding, and `2` means invalid
input or an input/output filesystem error.

## Testing strategy

Tests cover rule behaviour, positive and negative naming cases, file and
directory handling, source locations, CLI output formats, error handling, and
exit codes. Run them locally with `pytest` and lint with `ruff check .`.

The repository intentionally has no hosted GitHub Actions workflow. This keeps
the project usable without consuming the maintainer's GitHub Actions minutes;
contributors can run all checks locally.

## Non-goals

The static scanner does not certify WCAG conformance. It cannot reliably
evaluate rendered visibility, keyboard interaction, focus order, dynamic
updates, shadow DOM, embedded documents, or behaviour with assistive
technology. Those require browser-based and human testing.
