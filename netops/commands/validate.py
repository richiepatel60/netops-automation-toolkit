"""`netops validate` command: run health validators and print results."""
from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from netops.services.validator_service import run as run_validation
from netops.validators.base import Status

console = Console()

_COLOR = {"PASS": "green", "WARNING": "yellow", "FAIL": "red"}


def run() -> None:
    try:
        validation = run_validation()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        console.print(f"[red]\u2717 Validation failed:[/red] {exc}")
        raise typer.Exit(code=1)

    for device in validation["devices"]:
        table = Table(title=f"{device['label']} ({device['role']})")
        table.add_column("Category")
        table.add_column("Check")
        table.add_column("Status")
        table.add_column("Detail")
        for result in device["results"]:
            status = result.status.value if isinstance(result.status, Status) else str(result.status)
            color = _COLOR.get(status, "white")
            table.add_row(result.category, result.name, f"[{color}]{status}[/{color}]", result.message)
        console.print(table)
