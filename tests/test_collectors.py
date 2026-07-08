"""Tests for collectors using a fake Netmiko-style connection."""
import pytest

from netops.collectors import get_collector, router, switch

SHOW_IP_INT_BRIEF = (
    "Interface              IP-Address      OK? Method Status                Protocol\n"
    "GigabitEthernet0/0     10.0.0.1        YES manual up                    up\n"
    "GigabitEthernet0/1     unassigned      YES unset  administratively down down\n"
)


class FakeConnection:
    """Minimal stand-in for a Netmiko connection."""

    def __init__(self, responses):
        self.responses = responses
        self.commands = []

    def send_command(self, command, *args, **kwargs):
        self.commands.append(command)
        return self.responses.get(command, "")


def test_router_collect_runs_all_commands():
    conn = FakeConnection({"show ip interface brief": SHOW_IP_INT_BRIEF})
    result = router.collect(conn)

    assert conn.commands == router.ROUTER_COMMANDS
    assert set(result["raw"]) == set(router.ROUTER_COMMANDS)
    assert set(result["parsed"]) == set(router.ROUTER_COMMANDS)


def test_router_collect_parses_known_output():
    conn = FakeConnection({"show ip interface brief": SHOW_IP_INT_BRIEF})
    result = router.collect(conn)

    parsed = result["parsed"]["show ip interface brief"]
    assert len(parsed) == 2
    interfaces = {row["interface"] for row in parsed}
    assert "GigabitEthernet0/0" in interfaces


def test_unparseable_output_is_empty_list():
    conn = FakeConnection({"show version": "garbage that matches no template"})
    result = router.collect(conn)
    assert result["parsed"]["show version"] == []


def test_get_collector():
    assert get_collector("router") is router.collect
    assert get_collector("switch") is switch.collect
    assert get_collector("ROUTER") is router.collect


def test_get_collector_unknown_role():
    with pytest.raises(ValueError):
        get_collector("firewall")
