"""CML lab discovery workflow."""
from __future__ import annotations

from netops.connection.cml import find_lab, get_client, get_nodes
from netops.inventory.loader import get_lab_name, load_inventory
from netops.utils.config import load_config


def discover_lab(config=None, inventory=None) -> dict:
    """Authenticate to CML, locate the configured lab, and list its nodes.

    Returns a plain dict: ``{"lab_name", "lab_id", "nodes"}``.
    """
    config = config or load_config()
    inventory = inventory or load_inventory()
    lab_name = get_lab_name(inventory)

    client = get_client(config)
    lab = find_lab(client, lab_name)
    # Sync so node details are populated before we read them.
    try:
        lab.sync()
    except Exception:  # noqa: BLE001 - sync is best-effort; discovery still works
        pass
    return {"lab_name": lab.title, "lab_id": lab.id, "nodes": get_nodes(lab)}
