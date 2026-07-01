import typer
from rich.console import Console
from rich.table import Table

from netops.inventory.loader import load_inventory

console = Console()

app = typer.Typer(
    help="NetOps Automation Toolkit 🚀"
)


@app.command()
def inventory():
    """Display inventory."""

    data = load_inventory()

    table = Table(title="Network Inventory")

    table.add_column("Hostname")
    table.add_column("IP Address")
    table.add_column("Role")

    for device in data["devices"]:
        table.add_row(
            device["hostname"],
            device["ip"],
            device["role"]
        )

    console.print(table)


@app.command()
def connect():
    """Test SSH connectivity."""
    print("Connect command coming soon...")


@app.command()
def collect():
    """Collect device information."""
    print("Collect command coming soon...")


@app.command()
def validate():
    """Validate network health."""
    print("Validate command coming soon...")


@app.command()
def backup():
    """Backup configurations."""
    print("Backup command coming soon...")


@app.command()
def report():
    """Generate HTML report."""
    print("Report command coming soon...")


if __name__ == "__main__":
    app()