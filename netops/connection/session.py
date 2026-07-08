"""Context-manager helpers around Netmiko console sessions."""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from netops.connection.console import open_console
from netops.utils.config import CMLConfig


@contextmanager
def console_session(config: CMLConfig, lab_title: str, node_label: str) -> Iterator:
    """Yield an IOS console session and always disconnect afterwards."""
    connection = open_console(config, lab_title, node_label)
    try:
        yield connection
    finally:
        try:
            connection.disconnect()
        except Exception:
            # Disconnect is best-effort; never mask the original error.
            pass
