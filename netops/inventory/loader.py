"""Load and validate the YAML inventory (lab name + devices)."""
from __future__ import annotations

from pathlib import Path

import yaml

DEFAULT_INVENTORY = "inventory.yaml"


def load_inventory(file_path: str | Path = DEFAULT_INVENTORY) -> dict:
    """Read the inventory YAML file and return it as a dict."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Inventory file not found: {path}")

    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    if not data.get("devices"):
        raise ValueError("Inventory must define a non-empty 'devices' list.")

    return data


def get_lab_name(data: dict) -> str:
    """Return the configured lab name or raise if missing."""
    name = (data.get("lab") or {}).get("name")
    if not name:
        raise ValueError("Inventory must define 'lab.name'.")
    return name


def get_devices(data: dict) -> list[dict]:
    """Return the list of device dicts from the inventory."""
    return data.get("devices", [])