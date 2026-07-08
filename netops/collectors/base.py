"""Shared collection helper: run show commands and structure the output.

Collectors run raw show commands over a Netmiko-style connection and then parse
the captured text offline with ``ntc_templates``. Parsing offline (rather than
Netmiko's ``use_textfsm``) means each command runs only once over a slow console
and keeps the collectors easy to unit-test with canned output.
"""
from __future__ import annotations

from typing import Any, Protocol

from ntc_templates.parse import parse_output


class SupportsSendCommand(Protocol):
    """Minimal interface a collector needs from a connection."""

    def send_command(self, command_string: str, *args: Any, **kwargs: Any) -> str:
        ...


def collect_commands(
    connection: SupportsSendCommand,
    commands: list[str],
    platform: str = "cisco_ios",
) -> dict:
    """Run each command, returning ``{"raw": {...}, "parsed": {...}}``."""
    raw: dict[str, str] = {}
    parsed: dict[str, list] = {}
    for command in commands:
        text = connection.send_command(command)
        raw[command] = text
        try:
            parsed[command] = parse_output(
                platform=platform, command=command, data=text
            )
        except Exception:
            # No template match or a parse error: keep raw, skip structuring.
            parsed[command] = []
    return {"raw": raw, "parsed": parsed}
