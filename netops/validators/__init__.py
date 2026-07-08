"""Validators package: run role-appropriate validators over collected data."""
from __future__ import annotations

from netops.validators import cdp, interfaces, ospf, stp, trunk, vlan
from netops.validators.base import Result, Status

# Validators that apply to every device role.
_COMMON = [cdp]
_BY_ROLE = {
    "router": [interfaces, ospf],
    "switch": [vlan, trunk, stp],
}


def validate_device(device: dict) -> list[Result]:
    """Run all validators appropriate for a collected device.

    ``device`` is expected to carry ``role`` plus ``raw`` and ``parsed`` keys
    (as produced by the collectors).
    """
    role = (device.get("role") or "").lower()
    modules = list(_COMMON) + _BY_ROLE.get(role, [])

    results: list[Result] = []
    for module in modules:
        results.extend(module.validate(device))
    return results


__all__ = ["validate_device", "Result", "Status"]
