"""Tests for the service layer using fake sessions and discovery."""
from contextlib import contextmanager
from pathlib import Path

from netops.services.backup_service import backup_all, save_config
from netops.services.cml_service import list_labs
from netops.services.collector_service import collect_all, save_raw_outputs
from netops.services.report_service import build_context, generate
from netops.services.validator_service import validate_collection
from netops.validators.base import Result, Status

SHOW_IP_INT_BRIEF = (
    "Interface              IP-Address      OK? Method Status                Protocol\n"
    "GigabitEthernet0/0     10.0.0.1        YES manual up                    up\n"
)


class FakeConn:
    def __init__(self):
        self.commands = []

    def send_command(self, command, *args, **kwargs):
        self.commands.append(command)
        if command == "show ip interface brief":
            return SHOW_IP_INT_BRIEF
        if command == "show running-config":
            return "hostname R1\n!\nend\n"
        return ""


@contextmanager
def fake_session(config, lab_id, label):
    yield FakeConn()


def fake_discover(config, inventory):
    return {"lab_name": "InterVlan", "lab_id": "lab123", "nodes": []}


def _inventory():
    return {"lab": {"name": "InterVlan"}, "devices": [{"label": "R1", "role": "router"}]}


def test_save_raw_outputs(tmp_path):
    written = save_raw_outputs(tmp_path, "R1", {"show version": "IOS", "show ip route": "C 1.1.1.1"})
    assert len(written) == 2
    assert (tmp_path / "R1" / "show_version.txt").read_text() == "IOS"


def test_collect_all_with_fakes(tmp_path):
    result = collect_all(
        config=object(),
        inventory=_inventory(),
        output_dir=str(tmp_path),
        session_factory=fake_session,
        discover=fake_discover,
    )
    assert result["lab_name"] == "InterVlan"
    device = result["devices"][0]
    assert device["label"] == "R1"
    assert "show version" in device["raw"]
    assert (tmp_path / "R1" / "show_ip_interface_brief.txt").exists()


def test_backup_all_with_fakes(tmp_path):
    result = backup_all(
        config=object(),
        inventory=_inventory(),
        backup_dir=str(tmp_path),
        session_factory=fake_session,
        discover=fake_discover,
    )
    cfg = tmp_path / "R1.cfg"
    assert cfg.exists()
    assert "hostname R1" in cfg.read_text()
    assert result["backups"][0]["label"] == "R1"


def test_save_config(tmp_path):
    path = save_config(tmp_path, "SW1", "hostname SW1")
    assert Path(path).read_text() == "hostname SW1"


def test_validate_collection_and_report(tmp_path):
    collection = {
        "lab_name": "InterVlan",
        "devices": [
            {
                "label": "R1",
                "role": "router",
                "parsed": {"show ip interface brief": [
                    {"interface": "Gi0/0", "status": "up", "proto": "up"},
                ]},
                "raw": {},
            }
        ],
    }
    validation = validate_collection(collection)
    assert validation["devices"][0]["label"] == "R1"

    context = build_context(validation)
    assert context["summary"]["overall"] in {"HEALTHY", "WARNING", "CRITICAL"}
    assert context["summary"]["PASS"] >= 1

    out = generate(validation=validation, output_path=str(tmp_path / "report.html"))
    html = Path(out).read_text(encoding="utf-8")
    assert "NetOps Health Report" in html
    assert "InterVlan" in html


def test_build_context_counts_fail_as_critical():
    validation = {
        "lab_name": "X",
        "devices": [
            {"label": "R1", "role": "router", "results": [
                Result("Interfaces", "Gi0/0", Status.FAIL, "down"),
            ]},
        ],
    }
    context = build_context(validation)
    assert context["summary"]["FAIL"] == 1
    assert context["summary"]["overall"] == "CRITICAL"


class FakeLab:
    def __init__(self, title, lab_id, state, node_count):
        self.title = title
        self.id = lab_id
        self.state = state
        self._nodes = list(range(node_count))

    def sync(self):
        pass

    def nodes(self):
        return self._nodes


class FakeClient:
    def __init__(self, labs):
        self._labs = labs

    def all_labs(self, show_all=False):
        return self._labs


def test_list_labs():
    client = FakeClient([
        FakeLab("L2 Campus", "id1", "STARTED", 10),
        FakeLab("InterVlan", "id2", "DEFINED_ON_CORE", 2),
    ])
    result = list_labs(client=client)
    assert result[0] == {"title": "L2 Campus", "lab_id": "id1", "state": "STARTED", "nodes": 10}
    assert result[1]["nodes"] == 2
