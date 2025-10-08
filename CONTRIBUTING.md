# Contributing to MetaPurge-X

Thank you for your interest in contributing! This project is security- and privacy-focused. Please follow the guidance below to keep contributions safe, testable, and production-ready.

Ethical use only:
- Do not add features that facilitate misuse (e.g., tampering with evidence, hiding malicious activity).
- Prefer safe defaults and explicit consent for destructive actions.

Development setup:
- Python >= 3.11
- Install dev deps: `python -m pip install -e .[dev]`
- Run tests: `pytest -q`
- Lint: `ruff check .` and `black --check .`
- Format: `black .`
- Optional: `pre-commit install` to enable checks on commit.

Commit and PR guidelines:
- Include tests for new functionality and bug fixes.
- Keep changes minimal and focused.
- Update README/USAGE/docs when behavior or interfaces change.
- Ensure `pytest` and `ruff/black` pass locally before opening a PR.

Security and disclosure:
- Please read SECURITY.md.
- Report vulnerabilities privately via GitHub security advisories.

Release process:
- CI runs on pushes and PRs.
- Tag a release like `vX.Y.Z` to trigger PyPI and GitHub Release workflows.
- PyPI publishing requires `PYPI_API_TOKEN` configured in repo secrets.
