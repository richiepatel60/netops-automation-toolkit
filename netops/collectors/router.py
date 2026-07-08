"""Router operational data collection."""
from __future__ import annotations

from netops.collectors.base import collect_commands

ROUTER_COMMANDS = [
    "show version",
    "show ip interface brief",
    "show ip route",
    "show ip arp",
    "show ip ospf neighbor",
    "show cdp neighbors",
]


def collect(connection) -> dict:
    """Collect router show-command output from an IOS connection."""
    return collect_commands(connection, ROUTER_COMMANDS)
