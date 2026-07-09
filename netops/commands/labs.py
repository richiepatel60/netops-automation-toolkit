"""`netops labs` command: list all labs available on the CML controller."""
from __future__ import annotations

import typer
from rich.console import Console
from rich.prompt import IntPrompt
from rich.table import Table

from netops.inventory.loader import set_lab_name
from netops.services.cml_service import list_labs

console = Console()


def run(select: bool = False) -> None:
    try:
        labs = list_labs()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        console.print(f"[red]\u2717 Could not list labs:[/red] {exc}")
        raise typer.Exit(code=1)

    if not labs:
        console.print("[yellow]No labs found on the controller.[/yellow]")
        return

    table = Table(title="CML Labs")
    if select:
        table.add_column("#", justify="right")
    table.add_column("Title")
    table.add_column("State")
    table.add_column("Nodes", justify="right")
    table.add_column("Lab ID")
    for index, lab in enumerate(labs, start=1):
        cells = [
            lab["title"] or "(untitled)",
            str(lab["state"]),
            str(lab["nodes"]),
            lab["lab_id"],
        ]
        if select:
            cells.insert(0, str(index))
        table.add_row(*cells)
    console.print(table)

    if not select:
        console.print(
            "\nSet one under [cyan]lab.name[/cyan] in [bold]inventory.yaml[/bold], "
            "then run [green]netops connect[/green]."
        )
        return

    choice = IntPrompt.ask(
        "Select a lab by number",
        choices=[str(i) for i in range(1, len(labs) + 1)],
        show_choices=False,
    )
    chosen = labs[choice - 1]
    set_lab_name(chosen["title"])
    console.print(
        f"[green]\u2713 Selected[/green] [bold]{chosen['title']}[/bold] "
        "\u2014 saved to inventory.yaml. Run [green]netops connect[/green]."
    )
