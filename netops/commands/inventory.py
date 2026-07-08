"""`netops inventory` command: display the configured lab and devices."""
from __future__ import annotations

from rich.console import Console
from rich.table import Table

from netops.inventory.loader import get_devices, get_lab_name, load_inventory

console = Console()


def run() -> None:
    data = load_inventory()
    table = Table(title=f"Inventory — lab: {get_lab_name(data)}")
    table.add_column("Device")
    table.add_column("Role")
    for device in get_devices(data):
        table.add_row(str(device.get("label", "?")), str(device.get("role", "?")))
    console.print(table)
