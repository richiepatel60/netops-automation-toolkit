"""Configuration backup workflow: save each device's running-config."""
from __future__ import annotations

from pathlib import Path

from netops.connection.session import console_session
from netops.inventory.loader import get_devices, load_inventory
from netops.services.cml_service import discover_lab
from netops.utils.config import load_config

BACKUP_COMMAND = "show running-config"


def save_config(backup_dir, label: str, text: str) -> str:
    """Write a device's running-config to ``backup_dir/<label>.cfg``."""
    Path(backup_dir).mkdir(parents=True, exist_ok=True)
    path = Path(backup_dir) / f"{label}.cfg"
    path.write_text(text or "", encoding="utf-8")
    return str(path)


def backup_all(
    config=None,
    inventory=None,
    backup_dir="backups",
    *,
    session_factory=console_session,
    discover=discover_lab,
) -> dict:
    """Back up the running configuration of every device in the inventory."""
    config = config or load_config()
    inventory = inventory or load_inventory()
    info = discover(config, inventory)
    lab_title = info["lab_name"]

    saved = []
    for dev in get_devices(inventory):
        label = dev["label"]
        with session_factory(config, lab_title, label) as connection:
            running = connection.send_command(BACKUP_COMMAND)
        saved.append({"label": label, "path": save_config(backup_dir, label, running)})

    return {"lab_name": info["lab_name"], "backups": saved}
