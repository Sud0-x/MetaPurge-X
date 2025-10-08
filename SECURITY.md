# Security Model

This document summarizes security choices made in MetaPurge-X.

## Threat Model

- Adversaries: Untrusted recipients of sanitized files, malware attempting to reinsert metadata, and local tampering of audit logs.
- Out of scope: Compromise of the host OS, kernel-level adversaries, and physical access to the machine.

## Design Principles

- Offline-first: No network use by default; UI is local-only (127.0.0.1)
- Least privilege: Operations minimize required external dependencies
- Consent enforcement: Destructive operations require explicit consent phrases
- Transparency: JSON and SQLite audits include inputs, outputs, hashes, and signatures

## Cryptography

- Backups: AES-256-GCM for authenticated encryption
- KDF: Argon2id with parameters time=3, mem=65536 KB, parallelism=4
- Signing: RSA 3072-bit for audit record signatures
- HMAC: Random 256-bit key for per-record HMAC signatures

Keys are stored in $XDG_CONFIG_HOME/metapurge/keys and never transmitted.

## Forensic Mode

--forensic-mode ensures the tool never modifies originals and avoids side-effects. Strip operations become inspect-and-audit-only.

## Binary Integrity

Builds validate /opt/metapurge/bin/ffmpeg and /opt/metapurge/bin/exiftool against SHA256 checksums when provided. See third_party/README.md.

## UI Security

- Token-only local auth: Token file stored at $XDG_CONFIG_HOME/metapurge/token
- No external CDNs or remote resources
- CORS disabled; only local browser should access

## Safeguards in Batch Mode

- Preview + --confirm required
- Rate-limiting and backoff on repeated failures
- Per-file audits with hashes
