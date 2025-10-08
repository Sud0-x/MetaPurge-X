from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from argon2.low_level import Type, hash_secret_raw
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from ..config import get_paths


@dataclass
class RSAKeys:
    private_key_path: Path
    public_key_path: Path


def _ensure_rsa_keys() -> RSAKeys:
    paths = get_paths()
    priv = paths.keys_dir / "private.pem"
    pub = paths.keys_dir / "public.pem"
    if not priv.exists() or not pub.exists():
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=3072,
            backend=default_backend(),
        )
        public_key = private_key.public_key()
        pem_priv = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        pem_pub = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        priv.write_bytes(pem_priv)
        pub.write_bytes(pem_pub)
    return RSAKeys(private_key_path=priv, public_key_path=pub)


def _load_private_key():
    keys = _ensure_rsa_keys()
    return serialization.load_pem_private_key(keys.private_key_path.read_bytes(), password=None)


def _load_public_key():
    keys = _ensure_rsa_keys()
    return serialization.load_pem_public_key(keys.public_key_path.read_bytes())


# Argon2id parameters
ARGON_TIME = 3
ARGON_MEM_KIB = 65536
ARGON_PAR = 4


def _derive_key(password: bytes, salt: bytes) -> bytes:
    return hash_secret_raw(
        secret=password,
        salt=salt,
        time_cost=ARGON_TIME,
        memory_cost=ARGON_MEM_KIB,
        parallelism=ARGON_PAR,
        hash_len=32,
        type=Type.ID,
    )


def encrypt_file_to_json(src: Path, out_json: Path, keyfile: Optional[Path]) -> Path:
    if keyfile and keyfile.exists():
        password = keyfile.read_bytes()
    else:
        raise ValueError("Keyfile is required for encryption in offline mode")
    salt = os.urandom(16)
    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    data = src.read_bytes()
    ct = aesgcm.encrypt(nonce, data, None)
    doc = {
        "kdf": "argon2id",
        "kdf_params": {"t": ARGON_TIME, "m": ARGON_MEM_KIB, "p": ARGON_PAR},
        "alg": "AES-256-GCM",
        "salt": base64.b64encode(salt).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "ciphertext": base64.b64encode(ct).decode(),
        "original_name": src.name,
        "size": len(data),
    }
    out_json.write_text(json.dumps(doc, indent=2))
    return out_json


def decrypt_file_from_json(backup_json: Path, keyfile: Path, out: Optional[Path]) -> Path:
    doc = json.loads(backup_json.read_text())
    password = keyfile.read_bytes()
    salt = base64.b64decode(doc["salt"])  # type: ignore
    nonce = base64.b64decode(doc["nonce"])  # type: ignore
    ct = base64.b64decode(doc["ciphertext"])  # type: ignore
    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)
    data = aesgcm.decrypt(nonce, ct, None)
    out_path = out or (backup_json.parent / doc.get("original_name", "restored.bin"))
    out_path.write_bytes(data)
    return out_path


def sign_file(path: Path) -> Path:
    private_key = _load_private_key()
    data = path.read_bytes()
    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    sig_path = path.with_suffix(path.suffix + ".sig")
    sig_path.write_bytes(signature)
    return sig_path


def sign_bytes(data: bytes) -> bytes:
    private_key = _load_private_key()
    return private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )


def verify_signature(data: bytes, signature: bytes) -> bool:
    public_key = _load_public_key()
    try:
        public_key.verify(
            signature,
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
        return True
    except Exception:
        return False
