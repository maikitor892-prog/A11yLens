# A11yLens

A lightweight, developer-friendly static accessibility checker for HTML.

A11yLens scans local HTML files and reports common accessibility issues in the terminal or as JSON. It is designed to be easy to run locally and in continuous integration.

> **Project status:** early development (0.1.0). A11yLens performs heuristic, static checks. It does not certify WCAG conformance and cannot replace manual testing or assistive-technology testing.

## Features

The first version checks for:

- Images missing an `alt` attribute
- Links and buttons without a detectable accessible name
- Form controls without a detectable label
- Missing or empty document language
- Duplicate HTML IDs
- Skipped heading levels (reported as warnings)

## Requirements

- Python 3.10 or newer

## Install

Clone the repository and install it:

```bash
git clone https://github.com/maikitor892-prog/A11yLens.git
cd A11yLens
python -m pip install -e .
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

Create a JSON report:

```bash
a11ylens ./website --format json --output report.json
```

Create a SARIF 2.1.0 report for compatible code-scanning tools:

```bash
a11ylens ./website --format sarif --output a11ylens.sarif
```

A11yLens returns exit code `1` when it finds an error-level issue, making it suitable for CI. It returns `0` when no error-level issues are found and `2` when the supplied path is invalid.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Roadmap

- [x] Initial Python CLI and static HTML checks
- [x] JSON output and CI exit codes
- [x] SARIF 2.1.0 output for code-scanning workflows
- [ ] More robust accessible-name computation
- [ ] Additional HTML and ARIA checks with dedicated tests
- [ ] Browser-based checks for rendered pages
- [ ] Documentation and real-world test fixtures

Roadmap items are goals, not promises or release dates.

## Contributing

Bug reports, focused feature requests, tests, and documentation improvements are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

A11yLens is released under the MIT License. See [LICENSE](LICENSE).
