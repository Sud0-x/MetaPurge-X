from __future__ import annotations

from pathlib import Path
from typing import Dict, Set

import pikepdf

from ..audit.manager import create_audit_record
from ..utils import sha256_file


class PdfHandler:
    name = "pdf-handler"

    @staticmethod
    def supports(path: Path) -> bool:
        return path.suffix.lower() == ".pdf"

    @staticmethod
    def extract_metadata(path: Path) -> dict:
        info: Dict[str, object] = {}
        try:
            with pikepdf.open(str(path)) as pdf:
                try:
                    if pdf.docinfo:
                        info["docinfo"] = {k.name: str(v) for k, v in pdf.docinfo.items()}
                except Exception:
                    info["docinfo"] = {}
                try:
                    has_xmp = getattr(pdf.root, "Metadata", None) is not None
                    info["has_xmp"] = bool(has_xmp)
                except Exception:
                    info["has_xmp"] = False
        except Exception as e:
            # Return a non-crashing structure for unreadable or corrupted PDFs
            info["error"] = f"unreadable_pdf: {type(e).__name__}"
            info.setdefault("docinfo", {})
            info.setdefault("has_xmp", False)
        return info

    @staticmethod
    def strip_metadata(
        path: Path, *, preset: str, keep: Set[str], backup: bool, forensic: bool
    ) -> dict:
        out = path.with_name(path.stem + ".san" + path.suffix)
        if forensic:
            return {
                "path": str(path),
                "sanitized": False,
                "output": None,
                "forensic": True,
                "would_remove": ["DocInfo", "XMP", "JavaScript", "EmbeddedFiles"],
            }
        # Optional encrypted backup
        if backup:
            try:
                from ..crypto.crypto import encrypt_file_to_json

                encrypt_file_to_json(path, Path(str(path) + ".metapurge.bak.json"), None)
            except Exception:
                pass
        with pikepdf.open(str(path)) as pdf:
            # Remove docinfo
            try:
                pdf.docinfo.clear()
            except Exception:
                pass
            # Remove XMP
            try:
                if getattr(pdf.root, "Metadata", None):
                    pdf.root.Metadata = None
            except Exception:
                pass
            # Remove JavaScript and OpenAction
            try:
                if "/Names" in pdf.root and "/JavaScript" in pdf.root["/Names"]:
                    del pdf.root["/Names"]["/JavaScript"]
            except Exception:
                pass
            try:
                if "/OpenAction" in pdf.root:
                    del pdf.root["/OpenAction"]
            except Exception:
                pass
            # Remove embedded files
            try:
                if "/Names" in pdf.root and "/EmbeddedFiles" in pdf.root["/Names"]:
                    del pdf.root["/Names"]["/EmbeddedFiles"]
            except Exception:
                pass
            # Remove page-level actions
            try:
                for page in pdf.pages:
                    if "/AA" in page:
                        del page["/AA"]
            except Exception:
                pass
            # Save with deeper rewrite for strict preset
            save_kwargs = {}
            if preset == "strict":
                save_kwargs = dict(recompress_flate=True)
            pdf.save(str(out), **save_kwargs)

        audit_id = create_audit_record(
            action="strip",
            input_path=path,
            output_path=out,
            reason=f"pdf preset={preset}",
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
        raise RuntimeError("PDF conversion not supported")

    @staticmethod
    def extract_gps(path: Path) -> dict:
        return {}
