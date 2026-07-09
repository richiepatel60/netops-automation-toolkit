"""NetOps Automation Toolkit — CLI entry point.

This module only registers Typer commands; all workflow logic lives in the
``commands`` (thin wrappers) and ``services`` (business logic) layers.
"""
import sys

# Ensure UTF-8 output so status glyphs (checkmarks/crosses) render under Windows
# code pages and when stdout/stderr are redirected to a file or pipe.
for _stream in (sys.stdout, sys.stderr):
    _reconfigure = getattr(_stream, "reconfigure", None)
    if callable(_reconfigure):
        try:
            _reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass

import typer

from netops.commands import backup as backup_cmd
from netops.commands import collect as collect_cmd
from netops.commands import connect as connect_cmd
from netops.commands import inventory as inventory_cmd
from netops.commands import labs as labs_cmd
from netops.commands import report as report_cmd
from netops.commands import validate as validate_cmd

app = typer.Typer(help="NetOps Automation Toolkit 🚀")


@app.command()
def inventory():
    """Display the configured lab and devices."""
    inventory_cmd.run()


@app.command()
def connect():
    """Connect to CML and list the lab's devices."""
    connect_cmd.run()


@app.command()
def labs():
    """List all labs available on the CML controller."""
    labs_cmd.run()


@app.command()
def collect():
    """Collect operational show-command data from all devices."""
    collect_cmd.run()


@app.command()
def validate():
    """Validate network health (PASS / WARNING / FAIL)."""
    validate_cmd.run()


@app.command()
def backup():
    """Back up running configurations to backups/."""
    backup_cmd.run()


@app.command()
def report():
    """Generate an HTML health report under output/."""
    report_cmd.run()


if __name__ == "__main__":
    app()