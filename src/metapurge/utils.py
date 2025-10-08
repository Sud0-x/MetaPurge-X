from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from .config import prefer_bin


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha512_file(path: Path) -> str:
    h = hashlib.sha512()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cmd(
    args: list[str], *, check: bool = True, input_bytes: bytes | None = None
) -> subprocess.CompletedProcess:
    return subprocess.run(
        args, input=input_bytes, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check
    )


def exiftool_available() -> bool:
    return prefer_bin("exiftool") is not None


def ffmpeg_available() -> bool:
    return prefer_bin("ffmpeg") is not None


def file_ext(path: Path) -> str:
    return path.suffix.lower()


def load_json_safe(s: str) -> dict:
    try:
        return json.loads(s)
    except Exception:
        return {}


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True))
