"""Collectors package: role-based selection of show-command collectors."""
from __future__ import annotations

from typing import Callable

from netops.collectors import router, switch

_COLLECTORS: dict[str, Callable] = {
    "router": router.collect,
    "switch": switch.collect,
}


def get_collector(role: str) -> Callable:
    """Return the collect function for a device role.

    Raises:
        ValueError: if the role has no registered collector.
    """
    try:
        return _COLLECTORS[(role or "").lower()]
    except KeyError:
        raise ValueError(f"Unknown device role: {role!r}") from None
