"""`netops collect` command: gather operational data from all devices."""
from __future__ import annotations

import typer
from rich.console import Console

from netops.services.collector_service import collect_all

console = Console()


def run() -> None:
    try:
        result = collect_all()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        console.print(f"[red]\u2717 Collection failed:[/red] {exc}")
        raise typer.Exit(code=1)

    for device in result["devices"]:
        console.print(
            f"[green]\u2713[/green] {device['label']} — "
            f"{len(device['raw'])} command(s) collected"
        )
    console.print("[cyan]Raw outputs saved under output/[/cyan]")
