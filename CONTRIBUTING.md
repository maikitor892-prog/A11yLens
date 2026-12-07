# Contributing

Thanks for considering a contribution to A11yLens.

## Getting started

1. Fork the repository and create a feature branch.
2. Install the project in development mode: `python -m pip install -e ".[dev]"`.
3. Run the tests with `pytest`.
4. Run lint checks with `ruff check .`.

## Pull requests

- Explain the problem your change solves.
- Add or update tests for behavior changes.
- Keep checks conservative: avoid reporting a problem when the HTML does not provide enough evidence.
- Do not describe a static check as proof of WCAG conformance.
- Keep changes focused and document any new rule.

By contributing, you agree that your contributions are provided under the project's MIT License.
