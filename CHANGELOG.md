# Changelog

Notable changes to A11yLens are documented here.

## 0.1.0 - Unreleased

- Add an offline-first Python command-line interface for scanning HTML files and directories.
- Detect missing image alternative text, unnamed links and buttons, and unlabeled form controls.
- Detect linked image-map areas without alternative text and iframes without a non-empty title.
- Detect missing document language, duplicate IDs, missing `aria-labelledby` references, and labels pointing to missing controls.
- Report skipped visible heading levels as warnings.
- Add terminal, JSON, and SARIF 2.1.0 reports with stable exit codes.
- Expose a small public Python API for scanning HTML strings, files, and directories.
- Mark the package as typed and document its public API.
- Add regression tests for ARIA naming, labels, hidden content, parser edge cases, output formats, and source locations.
- Document rule behaviour, architecture, validation, support, contribution guidelines, and known limitations.
- Keep the runtime dependency footprint empty; development tools are optional.
- Keep hosted GitHub Actions disabled so contributors can run validation locally.

This version is not yet published as a package release. The changelog records
the current unreleased development state.
