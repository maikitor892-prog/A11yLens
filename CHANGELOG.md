# Changelog

Notable changes to A11yLens are documented here.

## 0.1.0 - Unreleased

- Add a Python command-line interface for scanning HTML files and directories.
- Report missing image alternative text, unnamed links and buttons, and unlabeled form controls.
- Detect missing document language, duplicate IDs, and skipped heading levels.
- Add JSON and SARIF 2.1.0 reports with CI-friendly exit codes.
- Add regression tests for ARIA naming, form labels, hidden elements, directory scanning, CLI output, and filesystem errors.
- Improve hidden-state parsing for inline CSS declarations and ignore images hidden by supported markers.
- Handle a limited set of implicit paragraph closures in malformed or abbreviated HTML.
- Document rule behaviour, architecture, project principles, and known limitations.
- Add contributor support guidance and citation metadata.
- Keep automated hosted CI optional; local tests and lint checks can be run by contributors.

This version is not yet published as a package release. The changelog records
the current unreleased development state.
