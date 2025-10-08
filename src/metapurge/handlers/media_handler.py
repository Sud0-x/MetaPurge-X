from __future__ import annotations

import json
from pathlib import Path
from typing import Set

from ..audit.manager import create_audit_record
from ..config import prefer_bin
from ..utils import run_cmd, sha256_file

VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".avi"}
AUDIO_EXTS = {".mp3", ".wav", ".flac", ".m4a"}


class MediaHandler:
    name = "media-handler"

    @staticmethod
    def supports(path: Path) -> bool:
        ext = path.suffix.lower()
        return ext in VIDEO_EXTS | AUDIO_EXTS

    @staticmethod
    def extract_metadata(path: Path) -> dict:
        ffprobe = prefer_bin("ffprobe") or prefer_bin("ffmpeg")
        if ffprobe is None:
            return {
                "warning": "ffprobe not found; place ffmpeg in /opt/metapurge/bin or install system-wide"
            }
        args = [
            ffprobe,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ]
        proc = run_cmd(args, check=False)
        if proc.returncode != 0:
            return {"error": proc.stderr.decode("utf-8", "ignore")}
        try:
            return json.loads(proc.stdout.decode("utf-8", "ignore"))
        except Exception:
            return {}

    @staticmethod
    def extract_gps(path: Path) -> dict:
        # Media containers rarely include GPS; try exiftool if available
        et = prefer_bin("exiftool")
        if et:
            proc = run_cmd(
                [et, "-n", "-GPSLatitude", "-GPSLongitude", "-j", str(path)], check=False
            )
            if proc.returncode == 0:
                try:
                    arr = json.loads(proc.stdout.decode("utf-8", "ignore"))
                    d = arr[0] if arr else {}
                    if "GPSLatitude" in d and "GPSLongitude" in d:
                        return {"lat": d["GPSLatitude"], "lon": d["GPSLongitude"]}
                except Exception:
                    pass
        return {}

    @staticmethod
    def strip_metadata(
        path: Path, *, preset: str, keep: Set[str], backup: bool, forensic: bool
    ) -> dict:
        if forensic:
            return {
                "path": str(path),
                "sanitized": False,
                "output": None,
                "forensic": True,
                "would_remove": ["container tags", "stream metadata"],
            }

        # Optional encrypted backup
        if backup:
            try:
                from ..crypto.crypto import encrypt_file_to_json

                encrypt_file_to_json(path, Path(str(path) + ".metapurge.bak.json"), None)
            except Exception:
                pass

        ff = prefer_bin("ffmpeg")
        if not ff:
            raise RuntimeError(
                "ffmpeg not found. Place a static binary at /opt/metapurge/bin/ffmpeg or install system-wide."
            )
        out = path.with_name(path.stem + ".san" + path.suffix)

        # Optional selective keeps for common tags
        metadata_flags: list[str] = []
        if keep:
            ffprobe = prefer_bin("ffprobe") or prefer_bin("ffmpeg")
            if ffprobe:
                p = run_cmd(
                    [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", str(path)],
                    check=False,
                )
                if p.returncode == 0:
                    try:
                        fmt = json.loads(p.stdout.decode("utf-8", "ignore")).get("format", {})
                        tags = fmt.get("tags", {})
                        for key in ["title", "artist", "album", "date", "track"]:
                            if key in keep and key in tags:
                                metadata_flags.extend(["-metadata", f"{key}={tags[key]}"])
                    except Exception:
                        pass

        args = [
            ff,
            "-y",
            "-i",
            str(path),
            "-map_metadata",
            "-1",
            *metadata_flags,
            "-c",
            "copy",
            str(out),
        ]
        proc = run_cmd(args, check=False)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.decode("utf-8", "ignore"))

        audit_id = create_audit_record(
            action="strip",
            input_path=path,
            output_path=out,
            reason=f"media preset={preset}",
        )
        return {
            "path": str(path),
            "sanitized": True,
            "output": str(out),
            "audit_id": audit_id,
            "hash_in": sha256_file(path),
            "hash_out": sha256_file(out),
        }

    @staticmethod
    def convert(path: Path, to_format: str) -> Path:
        ff = prefer_bin("ffmpeg")
        if not ff:
            raise RuntimeError(
                "ffmpeg not found for conversion. Place a static binary at /opt/metapurge/bin/ffmpeg or install system-wide."
            )
        out = path.with_suffix("." + to_format.lower())
        args = [ff, "-y", "-i", str(path), "-map_metadata", "-1", str(out)]
        proc = run_cmd(args, check=False)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.decode("utf-8", "ignore"))
        return out
