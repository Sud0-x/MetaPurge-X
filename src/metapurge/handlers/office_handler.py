from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Dict, Set

from docx import Document

from ..audit.manager import create_audit_record
from ..utils import sha256_file

DOCX_EXT = ".docx"
ODT_EXT = ".odt"


class OfficeHandler:
    name = "office-handler"

    @staticmethod
    def supports(path: Path) -> bool:
        ext = path.suffix.lower()
        return ext in {DOCX_EXT, ODT_EXT}

    @staticmethod
    def extract_metadata(path: Path) -> dict:
        info: Dict[str, object] = {}
        ext = path.suffix.lower()
        if ext == DOCX_EXT:
            try:
                doc = Document(str(path))
                cp = doc.core_properties
                info["core"] = {
                    "author": cp.author,
                    "category": cp.category,
                    "comments": cp.comments,
                    "content_status": cp.content_status,
                    "created": str(cp.created) if cp.created else None,
                    "last_modified_by": cp.last_modified_by,
                    "last_printed": str(cp.last_printed) if cp.last_printed else None,
                    "modified": str(cp.modified) if cp.modified else None,
                    "title": cp.title,
                }
            except Exception:
                info["core"] = {}
        else:
            # ODT: read meta.xml
            try:
                with zipfile.ZipFile(path, "r") as z:
                    if "meta.xml" in z.namelist():
                        info["meta_xml_present"] = True
                    else:
                        info["meta_xml_present"] = False
            except Exception:
                info["meta_xml_present"] = False
        return info

    @staticmethod
    def _sanitize_docx(in_path: Path, out_path: Path) -> None:
        # Remove docProps and macro files via zip manipulation
        remove_names = {
            "docProps/core.xml",
            "docProps/app.xml",
            "docProps/custom.xml",
            "word/vbaProject.bin",
            "customXml/",
        }
        with (
            zipfile.ZipFile(in_path, "r") as zin,
            zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout,
        ):
            for item in zin.infolist():
                name = item.filename
                if any(name == r or name.startswith(r) for r in remove_names):
                    continue
                data = zin.read(name)
                zout.writestr(name, data)

    @staticmethod
    def _sanitize_odt(in_path: Path, out_path: Path) -> None:
        with (
            zipfile.ZipFile(in_path, "r") as zin,
            zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout,
        ):
            for item in zin.infolist():
                name = item.filename
                if name == "meta.xml" or name.startswith("meta/"):
                    # Drop metadata
                    continue
                data = zin.read(name)
                zout.writestr(name, data)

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
                "would_remove": ["core properties", "custom properties", "macros"],
            }
        # Optional encrypted backup
        if backup:
            try:
                from ..crypto.crypto import encrypt_file_to_json

                encrypt_file_to_json(path, Path(str(path) + ".metapurge.bak.json"), None)
            except Exception:
                pass
        if path.suffix.lower() == DOCX_EXT:
            OfficeHandler._sanitize_docx(path, out)
        else:
            OfficeHandler._sanitize_odt(path, out)

        audit_id = create_audit_record(
            action="strip",
            input_path=path,
            output_path=out,
            reason=f"office preset={preset}",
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
        raise RuntimeError("Office convert not supported")

    @staticmethod
    def extract_gps(path: Path) -> dict:
        return {}
