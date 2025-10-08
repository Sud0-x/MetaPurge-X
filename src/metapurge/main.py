from __future__ import annotations

import json
import sys

import click

from .cli import cli
from .config import require_eula


def main() -> None:
    """CLI entry point that enforces EULA on first run and delegates to click CLI.

    We parse a pre-flag for EULA acceptance so users can run:
        metapurge --accept-eula I_ACCEPT_METAPURGE_EULA --help
    """
    # Simple pre-parse for --accept-eula if provided before click handles it
    accept_eula_value: str | None = None
    if "--accept-eula" in sys.argv:
        try:
            idx = sys.argv.index("--accept-eula")
            accept_eula_value = sys.argv[idx + 1]
        except Exception:
            pass

    # Enforce EULA acceptance (no-op if already accepted)
    require_eula(accept_eula_value)

    # Defer to Click CLI
    try:
        cli(prog_name="metapurge")
    except click.ClickException as exc:
        click.echo(json.dumps({"error": str(exc)}))
        sys.exit(exc.exit_code)


if __name__ == "__main__":
    main()
