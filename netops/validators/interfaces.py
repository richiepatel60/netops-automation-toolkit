"""Interface status validation (from ``show ip interface brief``)."""
from __future__ import annotations

from netops.validators.base import Result, Status, get_parsed

CATEGORY = "Interfaces"


def validate(collected: dict) -> list[Result]:
    rows = get_parsed(collected, "show ip interface brief")
    if not rows:
        return [Result(CATEGORY, "interfaces", Status.WARN, "No interface data collected.")]

    results: list[Result] = []
    for row in rows:
        status = (row.get("status") or "").lower()
        proto = (row.get("proto") or "").lower()
        name = row.get("interface", "?")
        if "administratively down" in status:
            continue  # intentionally shut down, not a fault
        if status == "up" and proto == "up":
            continue
        results.append(
            Result(
                CATEGORY,
                name,
                Status.FAIL,
                f"{name} is {status or 'unknown'}/{proto or 'unknown'}.",
            )
        )

    if not results:
        results.append(
            Result(CATEGORY, "interfaces", Status.PASS, "All active interfaces are up/up.")
        )
    return results
