"""VLAN validation (from ``show vlan brief``)."""
from __future__ import annotations

from netops.validators.base import Result, Status, get_parsed

CATEGORY = "VLANs"
# Default FDDI/token-ring VLANs are always "act/unsup"; not user-relevant.
RESERVED_VLANS = {"1002", "1003", "1004", "1005"}


def validate(collected: dict) -> list[Result]:
    rows = get_parsed(collected, "show vlan brief")
    if not rows:
        return [Result(CATEGORY, "vlans", Status.WARN, "No VLAN data collected.")]

    results: list[Result] = []
    counted = 0
    for row in rows:
        vid = str(row.get("vlan_id", "?"))
        if vid in RESERVED_VLANS:
            continue
        counted += 1
        status = (row.get("status") or "").lower()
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
            Result(CATEGORY, "vlans", Status.PASS, f"{counted} VLAN(s) active.")
        )
    return results
