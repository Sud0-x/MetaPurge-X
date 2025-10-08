#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
DIST_DIR="$PROJECT_ROOT/dist"
ENTRY="src/metapurge/__main__.py"

# Ensure we run from project root so relative paths resolve
cd "$PROJECT_ROOT"

# Activate virtual environment if it exists
if [[ -f ".venv/bin/activate" ]]; then
    source .venv/bin/activate
    echo "Activated virtual environment"
fi

echo "Checking for external dependencies..."

# Check for ffmpeg
if command -v ffmpeg >/dev/null 2>&1; then
    echo "Found ffmpeg: $(command -v ffmpeg)"
else
    echo "WARNING: ffmpeg not found in PATH. Some media operations will be unavailable." >&2
fi

# Check for exiftool
if command -v exiftool >/dev/null 2>&1; then
    echo "Found exiftool: $(command -v exiftool)"
else
    echo "WARNING: exiftool not found in PATH. Image/PDF metadata extraction will be limited." >&2
fi

# Ensure dist dir
mkdir -p "$DIST_DIR"

echo "Building MetaPurge-X binary with PyInstaller..."

# Build one-file binary with bundled assets
pyinstaller --clean --onefile -n metapurge \
  --add-data "src/metapurge/ui/templates:metapurge/ui/templates" \
  --add-data "src/metapurge/ui/static:metapurge/ui/static" \
  --add-data "EULA.txt:EULA.txt" \
  "$ENTRY"

# Check if build succeeded
if [[ -f "dist/metapurge" ]]; then
  echo "✅ Build succeeded: dist/metapurge"
  echo "Binary size: $(du -h dist/metapurge | cut -f1)"
  echo "To test the binary, run: ./dist/metapurge --help"
else
  echo "❌ ERROR: PyInstaller did not produce dist/metapurge" >&2
  exit 1
fi
