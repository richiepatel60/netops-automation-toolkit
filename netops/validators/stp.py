"""Spanning-tree validation (from ``show spanning-tree``)."""
from __future__ import annotations

from netops.validators.base import Result, Status, get_parsed

CATEGORY = "STP"
# Steady-state port statuses. Anything else is transitional/abnormal.
STABLE_STATES = {"FWD", "BLK", "LBK"}


def validate(collected: dict) -> list[Result]:
    rows = get_parsed(collected, "show spanning-tree")
    if not rows:
        return [Result(CATEGORY, "stp", Status.WARN, "No spanning-tree data collected.")]

    results: list[Result] = []
    for row in rows:
        state = (row.get("status") or "").upper()
        intf = row.get("interface", "?")
        vid = row.get("vlan_id", "?")
        if state not in STABLE_STATES:
            results.append(
                Result(
                    CATEGORY,
                    f"{intf} (VLAN {vid})",
                    Status.WARN,
                    f"{intf} in VLAN {vid} is in transitional STP state {state or 'unknown'}.",
                )
            )

    if not results:
        forwarding = sum(1 for r in rows if (r.get("status") or "").upper() == "FWD")
        results.append(
            Result(CATEGORY, "stp", Status.PASS, f"STP stable: {forwarding} forwarding port(s).")
        )
    return results
