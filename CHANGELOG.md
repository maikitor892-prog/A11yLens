# Changelog

Notable changes to A11yLens are documented here.

## 0.1.0 - Unreleased

- Add a Python command-line interface for scanning HTML files and directories.
- Report missing image alternative text, unnamed links and buttons, and unlabeled form controls.
- Detect missing document language, duplicate IDs, and skipped heading levels.
- Add JSON and SARIF 2.1.0 reports with CI-friendly exit codes.
- Add regression tests for ARIA naming, form labels, hidden elements, directory scanning, CLI output, and filesystem errors.
- Validate common `aria-labelledby` and label references.
- Document rule behaviour, project principles, and known limitations.
- Keep automated hosted CI optional; local tests and lint checks can be run by contributors.
