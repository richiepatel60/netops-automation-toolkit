"""Open Cisco IOS console sessions to CML nodes via the CML terminal server.

CML multiplexes device consoles over SSH to the controller. We connect with
Netmiko's ``terminal_server`` driver, attach to the target node's console line,
then ``redispatch`` the session to ``cisco_ios`` so higher layers receive an
ordinary Netmiko IOS connection and never need to know how it was established.

NOTE: The console-mux path is ``open /<lab title>/<node label>/<line>``
(confirmed against a live CML2 Console Server via its ``list`` command).
"""
from __future__ import annotations

import time

from netmiko import ConnectHandler, redispatch

from netops.utils.config import CMLConfig


def _ssh_host(host: str) -> str:
    """Strip any URL scheme so the value can be used as an SSH host."""
    for scheme in ("https://", "http://"):
        if host.startswith(scheme):
            host = host[len(scheme):]
    return host.split("/")[0].split(":")[0]


def open_console(config: CMLConfig, lab_title: str, node_label: str):
    """Return a Netmiko ``cisco_ios`` connection to a CML node's console."""
    connection = ConnectHandler(
        device_type="terminal_server",
        host=_ssh_host(config.host),
        username=config.username,
        password=config.password,
    )

    # Attach to the node's console line via the CML console mux. The mux path is
    # /<lab title>/<node label>/<line> (as reported by the mux "list" command).
    connection.write_channel(f"open /{lab_title}/{node_label}/0\r")
    time.sleep(2)
    connection.write_channel("\r")
    time.sleep(2)

    # Log in to IOS if the node presents an authentication prompt.
    output = connection.read_channel()
    if "Username" in output or "login:" in output.lower():
        connection.write_channel(config.device_username + "\r")
        time.sleep(0.5)
        connection.write_channel(config.device_password + "\r")
        time.sleep(1)

    # Promote the raw session to a fully featured IOS connection.
    redispatch(connection, device_type="cisco_ios")
    connection.find_prompt()
    try:
        connection.enable()
    except ValueError:
        # Node may already be in enable mode or have no enable secret.
        pass
    connection.disable_paging()  # 'terminal length 0' so long output isn't paged

    return connection
