"""VLAN validation (from ``show vlan brief``)."""
from __future__ import annotations

from netops.validators.base import Result, Status, get_parsed

CATEGORY = "VLANs"


def validate(collected: dict) -> list[Result]:
    rows = get_parsed(collected, "show vlan brief")
    if not rows:
        return [Result(CATEGORY, "vlans", Status.WARN, "No VLAN data collected.")]

    results: list[Result] = []
    for row in rows:
        status = (row.get("status") or "").lower()
        vid = row.get("vlan_id", "?")
        name = row.get("vlan_name", "")
        if status != "active":
            results.append(
                Result(
                    CATEGORY,
                    f"VLAN {vid}",
                    Status.WARN,
                    f"VLAN {vid} ({name}) status is {status or 'unknown'}.",
                )
            )

    if not results:
        results.append(
            Result(CATEGORY, "vlans", Status.PASS, f"{len(rows)} VLAN(s) active.")
        )
    return results
