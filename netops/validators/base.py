"""Shared types and helpers for validators.

Each validator receives a collected device mapping shaped like::

    {"raw": {command: text, ...}, "parsed": {command: [rows], ...}}

and returns a list of :class:`Result` objects with a PASS / WARNING / FAIL
status.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    PASS = "PASS"
    WARN = "WARNING"
    FAIL = "FAIL"


@dataclass
class Result:
    category: str
    name: str
    status: Status
    message: str


def get_parsed(collected: dict, command: str) -> list:
    """Return the parsed rows for a command (empty list if absent)."""
    return (collected.get("parsed") or {}).get(command, [])


def get_raw(collected: dict, command: str) -> str:
    """Return the raw text for a command (empty string if absent)."""
    return (collected.get("raw") or {}).get(command, "")
