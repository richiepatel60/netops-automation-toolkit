"""`netops backup` command: save each device's running configuration."""
from __future__ import annotations

import typer
from rich.console import Console

from netops.services.backup_service import backup_all

console = Console()


def run() -> None:
    try:
        result = backup_all()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        console.print(f"[red]\u2717 Backup failed:[/red] {exc}")
        raise typer.Exit(code=1)

    for item in result["backups"]:
        console.print(f"[green]\u2713[/green] {item['label']} → {item['path']}")
