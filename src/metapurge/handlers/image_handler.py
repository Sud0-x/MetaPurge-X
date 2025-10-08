from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Optional, Set

from ..audit.manager import create_audit_record
from ..config import prefer_bin
from ..utils import run_cmd, sha256_file

try:
    import piexif
    from PIL import Image
except Exception:  # pragma: no cover
    Image = None
    piexif = None


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".gif"}


class ImageHandler:
    name = "image-handler"

    @staticmethod
    def supports(path: Path) -> bool:
        return path.suffix.lower() in IMAGE_EXTS

    @staticmethod
    def _exiftool() -> Optional[str]:
        return prefer_bin("exiftool")

    @staticmethod
    def extract_metadata(path: Path) -> dict:
        et = ImageHandler._exiftool()
        if et:
            proc = run_cmd([et, "-json", "-all:all", str(path)], check=False)
            if proc.returncode == 0 and proc.stdout:
                try:
                    arr = json.loads(proc.stdout.decode("utf-8", "ignore"))
                    return arr[0] if isinstance(arr, list) and arr else {}
                except Exception:
                    pass
        # Fallback minimal EXIF via Pillow
        d: Dict[str, object] = {}
        if Image:
            try:
                with Image.open(path) as im:
                    d["format"] = im.format
                    if hasattr(im, "_getexif") and im._getexif():
                        d["exif_len"] = len(im._getexif())
                    d["size"] = im.size
            except Exception:
                pass
        return d

    @staticmethod
    def extract_gps(path: Path) -> dict:
        et = ImageHandler._exiftool()
        if et:
            proc = run_cmd(
                [et, "-n", "-GPSLatitude", "-GPSLongitude", "-j", str(path)], check=False
            )
            if proc.returncode == 0 and proc.stdout:
                try:
                    arr = json.loads(proc.stdout.decode("utf-8", "ignore"))
                    d = arr[0] if arr else {}
                    if "GPSLatitude" in d and "GPSLongitude" in d:
                        return {"lat": d["GPSLatitude"], "lon": d["GPSLongitude"]}
                except Exception:
                    pass
        # Fallback: none
        return {}

    @staticmethod
    def _pil_strip(path: Path, out: Path) -> None:
        if not Image:
            raise RuntimeError("Pillow not available; install Pillow for fallback image processing")
        with Image.open(path) as im:
            data = list(im.getdata())
            mode = im.mode
            fmt = im.format
            # Recreate image without metadata
            clean = Image.new(mode, im.size)
            clean.putdata(data)
            save_kwargs = {}
            if fmt == "JPEG" and piexif:
                save_kwargs["exif"] = b""  # strip EXIF
            clean.save(out)

    @staticmethod
    def strip_metadata(
        path: Path, *, preset: str, keep: Set[str], backup: bool, forensic: bool
    ) -> dict:
        out = path.with_name(path.stem + ".san" + path.suffix)
        if forensic:
            # In forensic mode, do not modify; just report what would happen
            return {
                "path": str(path),
                "sanitized": False,
                "output": None,
                "forensic": True,
                "would_remove": ["EXIF", "IPTC", "XMP", "GPS", "MakerNotes"],
            }

        # Optional encrypted backup
        if backup:
            try:
                from ..crypto.crypto import encrypt_file_to_json

                encrypt_file_to_json(path, Path(str(path) + ".metapurge.bak.json"), None)
            except Exception:
                # Backup requires --keyfile in standalone backup command; here we best-effort skip
                pass

        et = ImageHandler._exiftool()
        if et:
            # Prepare exiftool command: remove all metadata; selectively add back kept fields
            if out.exists():
                try:
                    out.unlink()
                except Exception:
                    pass
            args = [et, "-all=", "-XMP=", "-IPTC:all=", "-o", str(out), str(path)]
            proc = run_cmd(args, check=False)
            if proc.returncode != 0:
                raise RuntimeError(f"exiftool failed: {proc.stderr.decode('utf-8', 'ignore')}")

            # Re-apply kept fields from original if requested
            if keep:
                meta = ImageHandler.extract_metadata(path)
                set_args = [et]
                if "camera_model" in keep and "Model" in meta:
                    set_args.append(f"-Model={meta['Model']}")
                if "device" in keep and "Make" in meta:
                    set_args.append(f"-Make={meta['Make']}")
                if "artist" in keep and "Artist" in meta:
                    set_args.append(f"-Artist={meta['Artist']}")
                if "copyright" in keep and "Copyright" in meta:
                    set_args.append(f"-Copyright={meta['Copyright']}")
                if "orientation" in keep and "Orientation" in meta:
                    set_args.append(f"-Orientation={meta['Orientation']}")
                if "software" in keep and "Software" in meta:
                    set_args.append(f"-Software={meta['Software']}")
                if len(set_args) > 1:
                    set_args.extend(["-overwrite_original", str(out)])
                    run_cmd(set_args, check=False)
        else:
            # Fallback via Pillow
            ImageHandler._pil_strip(path, out)

        audit_id = create_audit_record(
            action="strip",
            input_path=path,
            output_path=out,
            reason=f"preset={preset}",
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
        out = path.with_suffix("." + to_format.lower())
        if to_format.lower() in {"jpg", "jpeg", "png", "webp", "gif"}:
            if not Image:
                raise RuntimeError("Pillow required for image conversion")
            with Image.open(path) as im:
                im.save(out)
            return out
        # Delegate to ffmpeg for other conversions
        ff = prefer_bin("ffmpeg")
        if not ff:
            raise RuntimeError("ffmpeg not available for conversion")
        args = [ff, "-y", "-i", str(path), str(out)]
        proc = run_cmd(args, check=False)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.decode("utf-8", "ignore"))
        return out
