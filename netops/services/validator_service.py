"""Validation workflow: collect data then run validators over it."""
from __future__ import annotations

from netops.services.collector_service import collect_all
from netops.validators import validate_device


def validate_collection(collection: dict) -> dict:
    """Run validators over an already-collected structure (pure function)."""
    devices = [
        {
            "label": dev["label"],
            "role": dev["role"],
            "results": validate_device(dev),
        }
        for dev in collection["devices"]
    ]
    return {"lab_name": collection["lab_name"], "devices": devices}


def run(config=None, inventory=None, **kwargs) -> dict:
    """Collect from the lab and return validation results."""
    collection = collect_all(config=config, inventory=inventory, **kwargs)
    return validate_collection(collection)
