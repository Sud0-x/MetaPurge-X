# Changelog

All notable changes to this project will be documented in this file.

## [0.1.2] - 2025-10-08
### Fixed
- Preserve original file extensions for sanitized outputs (use `.san` before extension), fixing ffmpeg output format detection and making sanitized files open with default apps.

### Changed
- CI installs dev extras via `pip install -e .[dev]` and adds a non-blocking dependency audit step.
- Makefile dev workflow updated to use extras.
- Added project URLs to pyproject metadata.

### Added
- GitHub Release workflow for tagged releases (PyPI publish if `PYPI_API_TOKEN` is set, plus GitHub Release assets).
- Pre-commit configuration for black and ruff.
- EditorConfig for consistent formatting.
- CONTRIBUTING guide.

[0.1.2]: https://github.com/metapurge-x/metapurge-x/releases/tag/v0.1.2
