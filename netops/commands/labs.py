"""`netops labs` command: list all labs available on the CML controller."""
from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from netops.services.cml_service import list_labs

console = Console()


def run() -> None:
    try:
        labs = list_labs()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        console.print(f"[red]\u2717 Could not list labs:[/red] {exc}")
        raise typer.Exit(code=1)

    if not labs:
        console.print("[yellow]No labs found on the controller.[/yellow]")
        return

    table = Table(title="CML Labs")
    table.add_column("Title")
    table.add_column("State")
    table.add_column("Nodes", justify="right")
    table.add_column("Lab ID")
    for lab in labs:
        table.add_row(
            lab["title"] or "(untitled)",
            str(lab["state"]),
            str(lab["nodes"]),
            lab["lab_id"],
        )
    console.print(table)
    console.print(
        "\nSet one under [cyan]lab.name[/cyan] in [bold]inventory.yaml[/bold], "
        "then run [green]netops connect[/green]."
    )
