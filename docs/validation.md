# Local validation checklist

A11yLens intentionally has no hosted GitHub Actions workflow. This avoids
consuming the maintainer's GitHub Actions minutes. Run the following checks
locally before proposing or publishing a change.

## 1. Install

Use Python 3.10 or newer:

```bash
python -m pip install -e ".[dev]"
```

Alternatively, run both the test suite and lint checks with `make check`.

## 2. Run tests

```bash
pytest
```

The test suite should finish with no failures. If a test fails, fix the
underlying behaviour or update the test only when the expected behaviour has
been deliberately changed and documented.

## 3. Run lint

```bash
ruff check .
```

Resolve reported issues rather than suppressing rules broadly.

## 4. Check the command-line interface

```bash
a11ylens --version
a11ylens examples/sample-clean.html
a11ylens examples/sample.html
a11ylens examples/sample.html --format json
a11ylens examples/sample.html --format sarif
```

Expected exit codes:

- Clean sample: `0`
- Sample with intentional findings: `1`
- Missing input path: `2`

## 5. Review the report formats

- Confirm JSON output parses as JSON.
- Confirm SARIF declares version `2.1.0`.
- Confirm each finding has a rule ID, message, file URI, and source line.
- Confirm warning-only findings do not produce exit code `1`.

## 6. Review documentation

When a rule changes, update [rules.md](rules.md) and add regression tests for
both a reported case and a case that should remain clean. Keep limitations
visible: A11yLens is a static heuristic checker, not a WCAG conformance tool.

No remote workflow or hosted CI run is required for these checks.
