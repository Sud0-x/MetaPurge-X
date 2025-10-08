#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
DIST_DIR="$PROJECT_ROOT/dist"
ENTRY="src/metapurge/__main__.py"

# Ensure we run from project root so relative paths resolve
cd "$PROJECT_ROOT"

# Prefer /opt/metapurge/bin, fallback to PATH
FFMPEG="/opt/metapurge/bin/ffmpeg"
EXIFTOOL="/opt/metapurge/bin/exiftool"

if [[ ! -x "$FFMPEG" ]]; then
  if command -v ffmpeg >/dev/null 2>&1; then
    FFMPEG=$(command -v ffmpeg)
  else
    echo "WARNING: ffmpeg not found at /opt/metapurge/bin or PATH. Some media operations will be unavailable." >&2
  fi
fi

if [[ ! -x "$EXIFTOOL" ]]; then
  if command -v exiftool >/dev/null 2>&1; then
    EXIFTOOL=$(command -v exiftool)
  else
    echo "WARNING: exiftool not found at /opt/metapurge/bin or PATH. Image/PDF metadata extraction will be limited." >&2
  fi
fi

# Optional checksum validation if provided
if [[ -f "$PROJECT_ROOT/third_party/checksums.txt" ]]; then
  echo "Validating third-party checksums..."
  if grep -E '^[0-9a-f]{64}[[:space:]]+/opt/metapurge/bin/' "$PROJECT_ROOT/third_party/checksums.txt" >/dev/null 2>&1; then
    sha256sum -c "$PROJECT_ROOT/third_party/checksums.txt" || {
      echo "Checksum validation failed. Please verify binaries in /opt/metapurge/bin." >&2
      exit 1
    }
  else
    echo "No checksum lines found. Skipping validation (populate third_party/checksums.txt)." >&2
  fi
fi

# Ensure dist dir
mkdir -p "$DIST_DIR"

# Build one-file binary with bundled assets
pyinstaller --clean --onefile -n metapurge \
  --add-data "src/metapurge/ui/templates:metapurge/ui/templates" \
  --add-data "src/metapurge/ui/static:metapurge/ui/static" \
  --add-data "EULA.txt:EULA.txt" \
  "$ENTRY"

# Move artifact
if [[ -f "dist/metapurge" ]]; then
  echo "Build succeeded: dist/metapurge"
else
  echo "ERROR: PyInstaller did not produce dist/metapurge" >&2
  exit 1
fi
