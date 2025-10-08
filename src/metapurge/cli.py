from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import click

from .config import is_forensic_mode, set_global_forensic_mode
from .handlers.image_handler import ImageHandler
from .handlers.media_handler import MediaHandler
from .handlers.office_handler import OfficeHandler
from .handlers.pdf_handler import PdfHandler
from .utils import sha256_file, sha512_file

# Optional generic handler using hachoir
try:
    from hachoir.metadata import extractMetadata
    from hachoir.parser import createParser
except Exception:  # pragma: no cover
    extractMetadata = None
    createParser = None


SUPPORTED_HANDLERS = [ImageHandler, PdfHandler, OfficeHandler, MediaHandler]


@dataclass
class Ctx:
    forensic: bool


def _select_handler(path: Path):
    for h in SUPPORTED_HANDLERS:
        if h.supports(path):
            return h
    return None


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.option(
    "--forensic-mode", is_flag=True, default=False, help="Inspect-only; never modify originals"
)
@click.option(
    "--accept-eula",
    type=str,
    default=None,
    help="Accept EULA with exact phrase I_ACCEPT_METAPURGE_EULA",
)
@click.pass_context
def cli(ctx: click.Context, forensic_mode: bool, accept_eula: Optional[str]):
    """MetaPurge-X: Metadata Inspector & Sanitizer"""
    set_global_forensic_mode(forensic_mode)
    ctx.obj = Ctx(forensic=forensic_mode)


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--format", "fmt", type=click.Choice(["json", "pretty-json"]), default="json")
@click.pass_obj
def inspect(ctx: Ctx, path: Path, fmt: str):
    """Inspect metadata and emit JSON."""
    handler = _select_handler(path)
    result: Dict[str, object] = {
        "path": str(path),
        "hash": sha256_file(path),
        "handler": handler.__name__ if handler else "generic",
        "metadata": {},
    }
    if handler:
        result["metadata"] = handler.extract_metadata(path)
    else:
        # Fallback to hachoir
        if createParser is None or extractMetadata is None:
            result["metadata"] = {"warning": "No handler and hachoir unavailable"}
        else:
            parser = createParser(str(path))
            if not parser:
                result["metadata"] = {"error": "Cannot parse file"}
            else:
                with parser:
                    md = extractMetadata(parser)
                    result["metadata"] = md.exportDictionary() if md else {}

    click.echo(json.dumps(result, indent=2 if fmt == "pretty-json" else None))


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--algo", type=click.Choice(["sha256", "sha512"]), default="sha256")
@click.pass_obj
def hash(ctx: Ctx, path: Path, algo: str):
    """Compute file hash (sha256 or sha512)."""
    h = sha256_file(path) if algo == "sha256" else sha512_file(path)
    click.echo(json.dumps({"path": str(path), "algo": algo, "hash": h}))


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--preset", type=click.Choice(["strict", "balanced", "audit-only"]), default="balanced"
)
@click.option(
    "--keep", multiple=True, help="Metadata fields to retain (e.g., camera_model, device)"
)
@click.option("--backup/--no-backup", default=True)
@click.option(
    "--keyfile",
    type=click.Path(exists=True, path_type=Path),
    required=False,
    help="Keyfile to use for encrypted backups",
)
@click.option("--consent", required=True, help="Must be: I_OWN_THIS_FILE_OR_HAVE_PERMISSION")
@click.pass_obj
def strip(
    ctx: Ctx,
    path: Path,
    preset: str,
    keep: List[str],
    backup: bool,
    keyfile: Optional[Path],
    consent: str,
):
    """Strip metadata from a single file with consent gate."""
    if consent != "I_OWN_THIS_FILE_OR_HAVE_PERMISSION":
        raise click.ClickException("Consent phrase mismatch. Refusing to proceed.")

    # Audit-only preset: only record an audit, no modifications
    if preset == "audit-only":
        from .audit.manager import create_audit_record

        aid = create_audit_record(
            action="audit-only", input_path=path, output_path=None, reason="audit-only preset"
        )
        click.echo(
            json.dumps(
                {"path": str(path), "sanitized": False, "audit_id": aid, "preset": "audit-only"}
            )
        )
        return

    handler = _select_handler(path)
    if not handler:
        raise click.ClickException("Unsupported file type")

    # Optional encrypted backup before modification
    if backup and not is_forensic_mode() and keyfile is not None:
        from .crypto.crypto import encrypt_file_to_json

        encrypt_file_to_json(path, Path(str(path) + ".metapurge.bak.json"), keyfile)

    result = handler.strip_metadata(
        path, preset=preset, keep=set(keep), backup=backup, forensic=is_forensic_mode()
    )
    click.echo(json.dumps(result))


@cli.command()
@click.argument("directory", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option(
    "--preset", type=click.Choice(["strict", "balanced", "audit-only"]), default="balanced"
)
@click.option("--keep", multiple=True)
@click.option("--threads", type=int, default=4)
@click.option("--confirm", is_flag=True, default=False)
@click.option(
    "--keyfile",
    type=click.Path(exists=True, path_type=Path),
    required=False,
    help="Keyfile to use for encrypted backups",
)
@click.option("--consent", required=True, help="Must be: I_OWN_THIS_FILE_OR_HAVE_PERMISSION")
@click.pass_obj
def batch(
    ctx: Ctx,
    directory: Path,
    preset: str,
    keep: List[str],
    threads: int,
    confirm: bool,
    keyfile: Optional[Path],
    consent: str,
):
    """Batch process a directory recursively. Preview requires --confirm to proceed."""
    if consent != "I_OWN_THIS_FILE_OR_HAVE_PERMISSION":
        raise click.ClickException("Consent phrase mismatch. Refusing to proceed.")

    files: List[Path] = [p for p in directory.rglob("*") if p.is_file()]
    summary = {
        "count": len(files),
        "dir": str(directory),
    }
    if not confirm:
        click.echo(json.dumps({"preview": summary}))
        return

    results = []
    keep_set = set(keep)

    # Audit-only path: record audits only
    if preset == "audit-only":
        from .audit.manager import create_audit_record

        for p in files:
            try:
                aid = create_audit_record(
                    action="audit-only", input_path=p, output_path=None, reason="batch audit-only"
                )
                results.append({"path": str(p), "sanitized": False, "audit_id": aid})
            except Exception as e:  # pragma: no cover
                results.append({"path": str(p), "error": str(e)})
        click.echo(json.dumps({"summary": summary, "results": results}))
        return

    from time import sleep

    error_count = 0

    with ThreadPoolExecutor(max_workers=max(1, threads)) as ex:
        futs = {}
        for p in files:
            h = _select_handler(p)
            if not h:
                continue
            # Optional encrypted backup prior to modification
            if keyfile is not None and not is_forensic_mode():
                try:
                    from .crypto.crypto import encrypt_file_to_json

                    encrypt_file_to_json(p, Path(str(p) + ".metapurge.bak.json"), keyfile)
                except Exception:
                    pass
            futs[
                ex.submit(
                    h.strip_metadata,
                    p,
                    preset=preset,
                    keep=keep_set,
                    backup=True,
                    forensic=is_forensic_mode(),
                )
            ] = str(p)
        for fut in as_completed(futs):
            try:
                results.append(fut.result())
            except Exception as e:  # pragma: no cover
                error_count += 1
                results.append({"path": futs[fut], "error": str(e)})
                if error_count % 5 == 0:
                    sleep(0.5)

    click.echo(json.dumps({"summary": summary, "results": results}))


@cli.command("convert")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--to", "to_format", required=True, help="Convert to format (e.g., jpg, png, webp, mp4, mp3)"
)
@click.pass_obj
def convert_cmd(ctx: Ctx, path: Path, to_format: str):
    """Convert file to a new format, removing metadata where possible."""
    handler = _select_handler(path)
    if not handler:
        raise click.ClickException("Unsupported file type for conversion")
    try:
        out = handler.convert(path, to_format)
        click.echo(json.dumps({"input": str(path), "output": str(out)}))
    except Exception as e:
        raise click.ClickException(str(e))


@cli.command("backup")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--encrypt", is_flag=True, default=True)
@click.option("--keyfile", type=click.Path(exists=True, path_type=Path), required=False)
@click.pass_obj
def backup_cmd(ctx: Ctx, path: Path, encrypt: bool, keyfile: Optional[Path]):
    """Create an encrypted backup JSON for PATH."""
    from .crypto.crypto import encrypt_file_to_json

    if not encrypt:
        raise click.ClickException("Only encrypted backups are supported")

    json_path = Path(str(path) + ".metapurge.bak.json")
    encrypt_file_to_json(path, json_path, keyfile)
    click.echo(json.dumps({"backup": str(json_path)}))


@cli.command("restore")
@click.argument("backup_json", type=click.Path(exists=True, path_type=Path))
@click.option("--keyfile", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--out", type=click.Path(path_type=Path), required=False)
@click.pass_obj
def restore_cmd(ctx: Ctx, backup_json: Path, keyfile: Path, out: Optional[Path]):
    """Restore from encrypted backup JSON to file."""
    from .crypto.crypto import decrypt_file_from_json

    out_path = decrypt_file_from_json(backup_json, keyfile, out)
    click.echo(json.dumps({"restored": str(out_path)}))


@cli.command("show-gps")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.pass_obj
def show_gps_cmd(ctx: Ctx, path: Path):
    """Show GPS coordinates if present."""
    handler = _select_handler(path)
    if not handler:
        raise click.ClickException("Unsupported file type")
    gps = handler.extract_gps(path)
    click.echo(json.dumps({"path": str(path), "gps": gps}))


@cli.command("sign")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.pass_obj
def sign_cmd(ctx: Ctx, path: Path):
    """Sign a file with the local RSA private key and produce .sig."""
    from .crypto.crypto import sign_file

    sig_path = sign_file(path)
    click.echo(json.dumps({"signature": str(sig_path)}))


@cli.command("audit-log")
@click.option("--list", "list_mode", is_flag=True, default=False)
@click.option("--id", "audit_id", type=str, required=False)
@click.pass_obj
def audit_log_cmd(ctx: Ctx, list_mode: bool, audit_id: Optional[str]):
    """List or show audit records."""
    from .audit.manager import get_audit_json, list_audits

    if list_mode:
        click.echo(json.dumps(list_audits()))
        return
    if audit_id:
        click.echo(get_audit_json(audit_id))
        return
    raise click.ClickException("Provide --list or --id <audit_id>")


@cli.command("verify-audit")
@click.argument("audit_id", type=str)
@click.pass_obj
def verify_audit_cmd(ctx: Ctx, audit_id: str):
    """Verify an audit record signature."""
    from .audit.manager import verify_audit

    ok = verify_audit(audit_id)
    click.echo(json.dumps({"audit_id": audit_id, "valid": ok}))


@cli.command("notarize")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), required=True)
@click.pass_obj
def notarize_cmd(ctx: Ctx, path: Path, out: Path):
    """Bundle file + audit + pubkey into a signed ZIP."""
    from .audit.manager import create_notary_zip

    z = create_notary_zip(path, out)
    click.echo(json.dumps({"zip": str(z)}))


@cli.command("ui")
@click.option("--host", default="127.0.0.1")
@click.option("--port", type=int, default=8080)
@click.pass_obj
def ui_cmd(ctx: Ctx, host: str, port: int):
    """Run offline Flask UI (local only)."""
    from .ui.flask_app import run_flask

    run_flask(host, port)
