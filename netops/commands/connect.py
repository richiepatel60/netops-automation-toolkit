"""`netops connect` command: connect to CML and list the lab's devices."""
from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from netops.services.cml_service import discover_lab

console = Console()


def run() -> None:
    try:
        info = discover_lab()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        console.print(f"[red]\u2717 Could not connect to CML:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print(f"[green]\u2713 Connected[/green] — lab [bold]{info['lab_name']}[/bold]")

    table = Table(title="Lab Devices")
    table.add_column("Node")
    table.add_column("Definition")
    table.add_column("State")
    for node in info["nodes"]:
        table.add_row(
            str(node.get("label")),
            str(node.get("node_definition") or "-"),
            str(node.get("state") or "-"),
        )
    console.print(table)