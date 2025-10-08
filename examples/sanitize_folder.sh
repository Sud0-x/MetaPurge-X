#!/usr/bin/env bash
set -euo pipefail

# Example offline batch sanitization of a folder
INPUT_DIR=${1:-"./"}
PRESET=${2:-"balanced"}
THREADS=${3:-4}

if [[ ! -d "$INPUT_DIR" ]]; then
  echo "Usage: $0 <input_dir> [preset] [threads]" >&2
  exit 1
fi

metapurge batch "$INPUT_DIR" --preset="$PRESET" --threads="$THREADS" --confirm --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"
