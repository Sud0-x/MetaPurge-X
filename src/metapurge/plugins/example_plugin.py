"""
Example plugin showing how to register a handler.
This plugin is illustrative and not automatically loaded.
"""

from __future__ import annotations

from pathlib import Path
from typing import Set


class ExampleTiffHandler:
    name = "example-tiff-handler"

    @staticmethod
    def supports(path: Path) -> bool:
        return path.suffix.lower() in {".tif", ".tiff"}

    @staticmethod
    def extract_metadata(path: Path) -> dict:
        # In a real plugin, call exiftool or parse TIFF tags
        return {"note": "example plugin metadata"}

    @staticmethod
    def strip_metadata(
        path: Path, *, preset: str, keep: Set[str], backup: bool, forensic: bool
    ) -> dict:
        # Real implementation would sanitize TIFF tags
        return {"path": str(path), "sanitized": False, "forensic": True}


def register():
    return [ExampleTiffHandler]
