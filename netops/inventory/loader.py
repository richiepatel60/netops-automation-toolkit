"""Load and validate the YAML inventory (lab name + devices)."""
from __future__ import annotations

import re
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


def set_lab_name(new_name: str, file_path: str | Path = DEFAULT_INVENTORY) -> None:
    """Update ``lab.name`` in the inventory file, preserving comments and layout."""
    path = Path(file_path)
    text = path.read_text(encoding="utf-8")

    def _replace(match):
        return f'{match.group(1)} "{new_name}"'

    new_text, count = re.subn(r"(?m)^(\s*name:).*$", _replace, text, count=1)
    if count == 0:
        raise ValueError("Could not find 'lab.name' in the inventory to update.")
    path.write_text(new_text, encoding="utf-8")