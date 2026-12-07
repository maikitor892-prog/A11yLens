# A11yLens

A lightweight, developer-friendly static accessibility checker for HTML.

A11yLens scans local HTML files and reports a focused set of common accessibility
issues. Results are available in the terminal, JSON, or SARIF 2.1.0.

> **Project status:** early development (0.1.0, unreleased). A11yLens uses static,
> heuristic checks. It does not certify WCAG conformance and cannot replace
> manual, keyboard, browser, or assistive-technology testing.

## Why A11yLens?

- Runs locally against HTML files or build output directories.
- Has no third-party runtime dependencies, browser engine, API key, or hosted service requirement.
- Produces terminal output for people and JSON or SARIF for other tools.
- Keeps its scope intentionally small and documents what static analysis cannot determine.

## What it checks

- Images and image submit controls missing alternative text
- Linked image-map areas without alternative text
- Iframes without a descriptive `title` attribute
- Links and buttons without a detectable accessible name
- Common submit, reset, and button input controls without a detectable name
- Input, select, and textarea controls without a detectable label
- Missing or empty document language
- Duplicate HTML IDs
- Missing references in `aria-labelledby`
- Labels whose `for` attribute points to no form control
- Skipped visible heading levels (reported as warnings)

See [the rule reference](docs/rules.md) for rule IDs, severity, recognised
patterns, and known limitations. The [architecture notes](docs/architecture.md)
describe the scanner pipeline. A small [Python API](docs/api.md) is also
available for integrating scans into other tools.

## Requirements

- Python 3.10 or newer

## Install

Clone the repository and install it:

```bash
git clone https://github.com/maikitor892-prog/A11yLens.git
cd A11yLens
python -m pip install .
```

For development, install the optional test and lint dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Scan one HTML file:

```bash
a11ylens path/to/index.html
```

Scan a directory recursively:

```bash
a11ylens ./website
```

Try the included examples:

```bash
a11ylens examples/sample-clean.html
a11ylens examples/sample.html
```

The clean example should return `0`; the intentionally problematic sample
demonstrates findings and should return `1`. Its expected terminal output is
provided in [examples/expected-output.txt](examples/expected-output.txt).

Create a JSON report:

```bash
a11ylens ./website --format json --output report.json
```

Create a SARIF 2.1.0 report for compatible code-scanning tools:

```bash
a11ylens ./website --format sarif --output a11ylens.sarif
```

### Exit codes

| Code | Meaning |
| --- | --- |
| `0` | No error-level findings were detected |
| `1` | At least one error-level finding was detected |
| `2` | The supplied path is invalid or an input/output operation failed |

Warnings alone do not cause exit code `1`. The exit code makes A11yLens usable
in local scripts and CI pipelines; the project does not require a hosted CI
service.

## Development

Run the complete local checks with the Makefile:

```bash
make check
```

Or run each command separately:

```bash
pytest
ruff check .
```

The tests cover scanner rules, common accessible-name patterns, hidden-state
handling, directory scanning, command-line output, exit codes, and SARIF
structure. See [local validation](docs/validation.md) for the full checklist.

## Project principles

- Prefer useful findings over a large number of speculative rules.
- Add regression tests when fixing a bug or introducing a rule.
- Document heuristic behaviour and known blind spots.
- Never describe a clean static scan as proof that a page is accessible.
- Keep the core scanner lightweight and usable offline.
- Do not run hosted CI automatically; contributors can validate changes locally.

## Roadmap

- [x] Initial Python CLI and static HTML checks
- [x] JSON output, exit codes, and SARIF 2.1.0
- [x] Initial regression tests for naming, labels, and common edge cases
- [x] Rule documentation and explicit limitations
- [x] Local-only validation guidance
- [ ] Expand HTML parsing and ARIA edge-case coverage
- [ ] Add representative real-world HTML fixtures
- [ ] Evaluate browser-assisted checks as a separate optional component

Roadmap items are goals, not promises or release dates.

## Contributing

Bug reports, focused feature requests, tests, and documentation improvements
are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before opening a pull request.

## Support and security

For usage questions and troubleshooting, see [SUPPORT.md](SUPPORT.md).
For private vulnerability reports, see [SECURITY.md](SECURITY.md).

## Citation

If you use A11yLens in research or a project, see [CITATION.cff](CITATION.cff).

## License

A11yLens is released under the MIT License. See [LICENSE](LICENSE).
