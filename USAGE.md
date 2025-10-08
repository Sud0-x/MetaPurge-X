# Usage Guide

This document outlines the CLI usage for MetaPurge-X.

Note: On first run, you must accept the EULA with the phrase I_ACCEPT_METAPURGE_EULA.

## Global Options

- --forensic-mode: Never modify originals; only inspect and write audits
- --accept-eula TEXT: Provide acceptance string on first run
- --config-dir PATH: Override config directory (defaults to $XDG_CONFIG_HOME/metapurge)

## Commands

### Core Commands
- **inspect PATH**: Extract metadata to JSON format
- **strip PATH**: Strip metadata with consent gate (requires --consent)
- **batch DIR**: Batch process directory recursively
- **hash PATH**: Compute file hash (SHA256 or SHA512)

### Conversion & Backup
- **convert PATH --to FORMAT**: Convert file to new format
- **backup PATH --encrypt --keyfile FILE**: Create encrypted backup
- **restore BACKUP.json --keyfile FILE**: Restore from encrypted backup

### GPS & Location
- **show-gps PATH**: Show GPS coordinates if present

### Security & Auditing
- **sign PATH**: Sign file with RSA private key
- **notarize PATH --out ZIP**: Bundle file + audit + pubkey into signed ZIP
- **audit-log [--list|--id AUDIT_ID]**: List or show audit records
- **verify-audit AUDIT_ID**: Verify audit record signature

### Web Interface
- **ui [--host HOST] [--port PORT]**: Run offline Flask web interface

## Examples

Inspect metadata:

```bash
metapurge inspect photo.jpg
```

Strip metadata with consent:

```bash
metapurge strip photo.jpg --preset=strict --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"
```

Audit-only (no modification; creates signed audit record only):

```bash
metapurge strip photo.jpg --preset=audit-only --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"
```

Batch sanitize recursively:

```bash
metapurge batch /data/photos --preset=balanced --threads=4 --confirm --consent="I_OWN_THIS_FILE_OR_HAVE_PERMISSION"
```

Create encrypted backup:

```bash
metapurge backup photo.jpg --encrypt --keyfile=$HOME/.config/metapurge/backup.key
```

Restore from backup:

```bash
metapurge restore photo.jpg.metapurge.bak.json --keyfile=$HOME/.config/metapurge/backup.key
```

Run UI:

```bash
metapurge ui --host 127.0.0.1 --port 8080
```
