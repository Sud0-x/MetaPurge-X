#!/usr/bin/env bash
# Compute SHA256 checksums for local third-party binaries used by MetaPurge-X
# Outputs to third_party/checksums.txt
set -euo pipefail
PROJECT_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
OUT="$PROJECT_ROOT/third_party/checksums.txt"

FFMPEG="/opt/metapurge/bin/ffmpeg"
EXIFTOOL="/opt/metapurge/bin/exiftool"

{
  echo "# MetaPurge-X third-party checksums (SHA256)"
  echo "# Generated on $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  if [[ -x "$FFMPEG" ]]; then
    sha256sum "$FFMPEG"
  else
    echo "# ffmpeg not found at $FFMPEG; place a static binary and re-run"
  fi
  if [[ -x "$EXIFTOOL" ]]; then
    sha256sum "$EXIFTOOL"
  else
    echo "# exiftool not found at $EXIFTOOL; place the binary and re-run"
  fi
} > "$OUT"

echo "Wrote checksums to $OUT"
