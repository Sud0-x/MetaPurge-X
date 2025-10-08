from __future__ import annotations

import os
import secrets
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

CONFIG_DIRNAME = "metapurge"
EULA_ACCEPT_FILE = "eula.accept"
TOKEN_FILE = "token"
KEYS_DIRNAME = "keys"
AUDITS_DB = "audits.db"
AUDITS_JSON_DIR = "audits"
HMAC_KEY_FILE = "hmac.key"

_GLOBAL_FORENSIC: bool = False


def set_global_forensic_mode(enabled: bool) -> None:
    global _GLOBAL_FORENSIC
    _GLOBAL_FORENSIC = enabled


def is_forensic_mode() -> bool:
    return _GLOBAL_FORENSIC


@dataclass(frozen=True)
class Paths:
    config_dir: Path
    keys_dir: Path
    eula_file: Path
    token_file: Path
    audits_db: Path
    audits_json_dir: Path
    hmac_key_file: Path


def get_config_dir() -> Path:
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if not xdg:
        xdg = str(Path.home() / ".config")
    cfg = Path(xdg) / CONFIG_DIRNAME
    cfg.mkdir(parents=True, exist_ok=True)
    return cfg


def get_paths() -> Paths:
    cfg = get_config_dir()
    keys = cfg / KEYS_DIRNAME
    keys.mkdir(parents=True, exist_ok=True)
    audits_json = cfg / AUDITS_JSON_DIR
    audits_json.mkdir(parents=True, exist_ok=True)
    return Paths(
        config_dir=cfg,
        keys_dir=keys,
        eula_file=cfg / EULA_ACCEPT_FILE,
        token_file=cfg / TOKEN_FILE,
        audits_db=cfg / AUDITS_DB,
        audits_json_dir=audits_json,
        hmac_key_file=cfg / HMAC_KEY_FILE,
    )


def has_eula_acceptance() -> bool:
    return get_paths().eula_file.exists()


def record_eula_acceptance(phrase: str) -> None:
    p = get_paths().eula_file
    if not phrase or phrase.strip() != "I_ACCEPT_METAPURGE_EULA":
        raise ValueError("EULA acceptance requires exact phrase I_ACCEPT_METAPURGE_EULA")
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    p.write_text(f"accepted={ts}\n")


def require_eula(accept_phrase: Optional[str]) -> None:
    if has_eula_acceptance():
        return
    if not accept_phrase:
        # Show a minimal prompt via exception; CLI will print JSON error nicely
        raise SystemExit(
            "EULA not accepted. Re-run with --accept-eula I_ACCEPT_METAPURGE_EULA or see EULA.txt"
        )
    record_eula_acceptance(accept_phrase)


def ensure_token() -> str:
    tfile = get_paths().token_file
    if tfile.exists():
        return tfile.read_text().strip()
    token = secrets.token_urlsafe(24)
    tfile.write_text(token)
    return token


def prefer_bin(name: str) -> Optional[str]:
    # Prefer /opt/metapurge/bin, else PATH
    opt = Path("/opt/metapurge/bin") / name
    if opt.exists() and os.access(opt, os.X_OK):
        return str(opt)
    from shutil import which

    return which(name)
