"""Switch operational data collection."""
from __future__ import annotations

from netops.collectors.base import collect_commands

SWITCH_COMMANDS = [
    "show vlan brief",
    "show interfaces trunk",
    "show spanning-tree",
    "show mac address-table",
    "show cdp neighbors",
]


def collect(connection) -> dict:
    """Collect switch show-command output from an IOS connection."""
    return collect_commands(connection, SWITCH_COMMANDS)
