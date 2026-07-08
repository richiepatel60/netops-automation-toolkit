"""Collection workflow: open console sessions and gather show-command output."""
from __future__ import annotations

from pathlib import Path

from netops.collectors import get_collector
from netops.connection.session import console_session
from netops.inventory.loader import get_devices, load_inventory
from netops.services.cml_service import discover_lab
from netops.utils.config import load_config


def _safe_name(command: str) -> str:
    return command.replace(" ", "_").replace("/", "-")


def save_raw_outputs(output_dir, label: str, raw: dict) -> list[str]:
    """Write each command's raw output to ``output_dir/<label>/<command>.txt``."""
    device_dir = Path(output_dir) / label
    device_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for command, text in raw.items():
        path = device_dir / f"{_safe_name(command)}.txt"
        path.write_text(text or "", encoding="utf-8")
        written.append(str(path))
    return written


def collect_all(
    config=None,
    inventory=None,
    output_dir="output",
    *,
    session_factory=console_session,
    discover=discover_lab,
) -> dict:
    """Collect show-command data from every device in the inventory."""
    config = config or load_config()
    inventory = inventory or load_inventory()
    info = discover(config, inventory)
    lab_title = info["lab_name"]

    devices = []
    for dev in get_devices(inventory):
        label, role = dev["label"], dev["role"]
        collector = get_collector(role)
        with session_factory(config, lab_title, label) as connection:
            collected = collector(connection)
        save_raw_outputs(output_dir, label, collected["raw"])
        devices.append({"label": label, "role": role, **collected})

    return {"lab_name": info["lab_name"], "devices": devices}
