from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import sqlite3
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Optional

from ..config import get_paths
from ..crypto.crypto import _ensure_rsa_keys, sign_bytes, verify_signature
from ..utils import sha256_file


@dataclass
class AuditRecord:
    id: str
    timestamp: str
    action: str
    input_path: str
    output_path: Optional[str]
    input_sha256: str
    output_sha256: Optional[str]
    user_id: str
    reason: str
    rsa_signature_b64: Optional[str] = None
    hmac_b64: Optional[str] = None


SCHEMA = """
CREATE TABLE IF NOT EXISTS audits (
  id TEXT PRIMARY KEY,
  timestamp TEXT NOT NULL,
  action TEXT NOT NULL,
  input_path TEXT NOT NULL,
  output_path TEXT,
  input_sha256 TEXT NOT NULL,
  output_sha256 TEXT,
  user_id TEXT NOT NULL,
  reason TEXT NOT NULL,
  rsa_signature_b64 TEXT,
  hmac_b64 TEXT
);
"""


def _db() -> sqlite3.Connection:
    paths = get_paths()
    conn = sqlite3.connect(str(paths.audits_db))
    conn.execute(SCHEMA)
    return conn


def _hmac_key() -> bytes:
    p = get_paths().hmac_key_file
    if p.exists():
        return p.read_bytes()
    key = os.urandom(32)
    p.write_bytes(key)
    return key


def _compute_hmac(data: bytes) -> bytes:
    key = _hmac_key()
    return hmac.new(key, data, hashlib.sha256).digest()


def create_audit_record(
    *, action: str, input_path: Path, output_path: Optional[Path], reason: str
) -> str:
    _ensure_rsa_keys()
    aid = str(uuid.uuid4())
    ts = __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime())
    input_hash = sha256_file(input_path)
    output_hash = sha256_file(output_path) if output_path and output_path.exists() else None
    user_id = os.environ.get("USER") or os.environ.get("LOGNAME") or "unknown"
    rec = AuditRecord(
        id=aid,
        timestamp=ts,
        action=action,
        input_path=str(input_path.resolve()),
        output_path=str(output_path.resolve()) if output_path else None,
        input_sha256=input_hash,
        output_sha256=output_hash,
        user_id=user_id,
        reason=reason,
    )
    # Serialize JSON and sign
    json_bytes = json.dumps(asdict(rec), sort_keys=True).encode()
    signature = sign_bytes(json_bytes)
    rec.rsa_signature_b64 = base64.b64encode(signature).decode()
    rec.hmac_b64 = base64.b64encode(_compute_hmac(json_bytes)).decode()

    # Store in sqlite
    conn = _db()
    with conn:
        conn.execute(
            "INSERT INTO audits (id, timestamp, action, input_path, output_path, input_sha256, output_sha256, user_id, reason, rsa_signature_b64, hmac_b64) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                rec.id,
                rec.timestamp,
                rec.action,
                rec.input_path,
                rec.output_path,
                rec.input_sha256,
                rec.output_sha256,
                rec.user_id,
                rec.reason,
                rec.rsa_signature_b64,
                rec.hmac_b64,
            ),
        )

    # Store JSON file per record
    json_path = get_paths().audits_json_dir / f"{aid}.json"
    json_path.write_text(json.dumps(asdict(rec), indent=2, sort_keys=True))
    return aid


def list_audits() -> list[dict[str, Any]]:
    conn = _db()
    rows = conn.execute(
        "SELECT id, timestamp, action, input_path, output_path FROM audits ORDER BY timestamp DESC"
    ).fetchall()
    return [
        {"id": r[0], "timestamp": r[1], "action": r[2], "input_path": r[3], "output_path": r[4]}
        for r in rows
    ]


def get_audit_json(audit_id: str) -> str:
    p = get_paths().audits_json_dir / f"{audit_id}.json"
    if not p.exists():
        raise FileNotFoundError(f"Audit JSON not found: {audit_id}")
    return p.read_text()


def verify_audit(audit_id: str) -> bool:
    p = get_paths().audits_json_dir / f"{audit_id}.json"
    if not p.exists():
        return False
    doc = json.loads(p.read_text())
    sig_b64 = doc.get("rsa_signature_b64")
    if not sig_b64:
        return False
    sig = base64.b64decode(sig_b64)
    # Verify signature over canonical JSON matching the original signed shape.
    # The record was signed before signatures were set, with rsa_signature_b64 and hmac_b64 as null.
    doc_clean = dict(doc)
    doc_clean["rsa_signature_b64"] = None
    doc_clean["hmac_b64"] = None
    data = json.dumps(doc_clean, sort_keys=True).encode()
    return verify_signature(data, sig)


def create_notary_zip(sanitized_file: Path, out_zip: Path) -> Path:
    import zipfile

    conn = _db()
    row = conn.execute(
        "SELECT id FROM audits WHERE output_path = ? ORDER BY timestamp DESC LIMIT 1",
        (str(sanitized_file.resolve()),),
    ).fetchone()
    if not row:
        raise RuntimeError("No audit record found for sanitized file")
    aid = row[0]
    audit_json = get_paths().audits_json_dir / f"{aid}.json"
    pub = _ensure_rsa_keys().public_key_path

    manifest = {
        "file": str(sanitized_file.name),
        "file_sha256": sha256_file(sanitized_file),
        "audit_id": aid,
    }
    manifest_bytes = json.dumps(manifest, sort_keys=True).encode()
    sig = sign_bytes(manifest_bytes)

    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(sanitized_file, arcname=sanitized_file.name)
        z.write(audit_json, arcname=f"audit/{aid}.json")
        z.write(pub, arcname="public.pem")
        z.writestr("manifest.json", manifest_bytes)
        z.writestr("manifest.sig", sig)

    return out_zip
