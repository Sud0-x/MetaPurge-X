# Plugin API

MetaPurge-X plugins allow adding format-specific inspectors/sanitizers.

## Plugin Discovery

- Place plugin modules under `src/metapurge/plugins/`
- Each plugin should expose a `register()` function returning a list of handler classes or callables.

## Handler Interface

A handler should implement:

- `supports(path: Path) -> bool`
- `extract_metadata(path: Path) -> dict`
- `strip_metadata(path: Path, *, preset: str, keep: set[str]) -> Path`

Optional utility methods:
- `name: str` attribute for identification

## Example

```python
from pathlib import Path
from typing import Set

class TiffHandler:
    name = "tiff-handler"

    @staticmethod
    def supports(path: Path) -> bool:
        return path.suffix.lower() in {".tif", ".tiff"}

    @staticmethod
    def extract_metadata(path: Path) -> dict:
        # Call exiftool if available or fallback to piexif
        return {}

    @staticmethod
    def strip_metadata(path: Path, *, preset: str, keep: Set[str]) -> Path:
        # Implement sanitize
        return path


def register():
    return [TiffHandler]
```
