"""CDP neighbor validation (from ``show cdp neighbors``)."""
from __future__ import annotations

from netops.validators.base import Result, Status, get_parsed

CATEGORY = "CDP"


def validate(collected: dict) -> list[Result]:
    rows = get_parsed(collected, "show cdp neighbors")
    if not rows:
        return [Result(CATEGORY, "cdp", Status.WARN, "No CDP neighbors discovered.")]

    neighbors = ", ".join(sorted({row.get("neighbor_name", "?") for row in rows}))
    return [
        Result(CATEGORY, "cdp", Status.PASS, f"{len(rows)} CDP neighbor(s): {neighbors}.")
    ]
