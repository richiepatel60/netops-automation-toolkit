"""OSPF neighbor validation (from ``show ip ospf neighbor``)."""
from __future__ import annotations

from netops.validators.base import Result, Status, get_parsed, get_raw

CATEGORY = "OSPF"


def validate(collected: dict) -> list[Result]:
    rows = get_parsed(collected, "show ip ospf neighbor")
    raw = get_raw(collected, "show ip ospf neighbor")

    if not rows:
        if raw.strip():
            return [Result(CATEGORY, "ospf", Status.WARN, "OSPF is enabled but no neighbors are up.")]
        return []  # OSPF not configured -> stay silent

    results: list[Result] = []
    for row in rows:
        state = (row.get("state") or "").upper()
        nid = row.get("neighbor_id", "?")
        # FULL adjacencies are healthy; DROTHER<->DROTHER rest at 2WAY by design.
        if "FULL" in state or state.startswith("2WAY"):
            continue
        results.append(
            Result(CATEGORY, nid, Status.FAIL, f"OSPF neighbor {nid} is in state {state or 'unknown'}.")
        )

    if not any(r.status is Status.FAIL for r in results):
        results.append(
            Result(CATEGORY, "ospf", Status.PASS, f"{len(rows)} OSPF neighbor(s) established.")
        )
    return results
