"""`netops report` command: generate an HTML health report."""
from __future__ import annotations

import webbrowser
from pathlib import Path

import typer
from rich.console import Console

from netops.services.report_service import generate

console = Console()


def run(open_report: bool = False) -> None:
    try:
        path = generate()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        console.print(f"[red]\u2717 Report generation failed:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print(f"[green]\u2713 Report written:[/green] {path}")

    if open_report:
        webbrowser.open(Path(path).resolve().as_uri())
        console.print("[cyan]Opening in your browser\u2026[/cyan]")
