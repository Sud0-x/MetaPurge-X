# Usage Guide

This document outlines the CLI usage for MetaPurge-X.

Note: On first run, you must accept the EULA with the phrase I_ACCEPT_METAPURGE_EULA.

## Global Options

- --forensic-mode: Never modify originals; only inspect and write audits
- --accept-eula TEXT: Provide acceptance string on first run
- --config-dir PATH: Override config directory (defaults to $XDG_CONFIG_HOME/metapurge)

## Commands

- inspect PATH: Extracts metadata to JSON
- strip PATH [--preset strict|balanced|audit-only] [--backup/--no-backup] [--keyfile FILE] [--keep field]... [--consent text]
- batch DIR [--preset ...] [--threads N] [--confirm]
- convert PATH --to FORMAT
- backup PATH --encrypt --keyfile FILE
- restore PATH.bak.json --keyfile FILE
- show-gps PATH
- hash PATH
- sign PATH
- notarize PATH --out ZIP
- audit-log [--list]
- verify-audit AUDIT_ID
- ui [--host 127.0.0.1] [--port 8080]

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
