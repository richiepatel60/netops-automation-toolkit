"""Tests for configuration and inventory loading."""
import pytest

from netops.inventory.loader import get_devices, get_lab_name, load_inventory, set_lab_name
from netops.utils.config import CMLConfig, load_config


def _write_inventory(tmp_path, text):
    path = tmp_path / "inventory.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_load_inventory_ok(tmp_path):
    path = _write_inventory(
        tmp_path,
        "lab:\n  name: InterVlan\ndevices:\n  - label: R1\n    role: router\n",
    )
    data = load_inventory(path)
    assert get_lab_name(data) == "InterVlan"
    assert get_devices(data)[0]["label"] == "R1"


def test_load_inventory_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_inventory(tmp_path / "nope.yaml")


def test_load_inventory_no_devices(tmp_path):
    path = _write_inventory(tmp_path, "lab:\n  name: X\ndevices: []\n")
    with pytest.raises(ValueError):
        load_inventory(path)


def test_get_lab_name_missing(tmp_path):
    data = {"devices": [{"label": "R1", "role": "router"}]}
    with pytest.raises(ValueError):
        get_lab_name(data)


def test_set_lab_name_updates_and_preserves_devices(tmp_path):
    path = _write_inventory(
        tmp_path,
        '# a comment\nlab:\n  name: "Old"\ndevices:\n  - label: SW1\n    role: switch\n',
    )
    set_lab_name("New Lab", path)
    data = load_inventory(path)
    assert get_lab_name(data) == "New Lab"
    assert get_devices(data)[0]["label"] == "SW1"
    assert "# a comment" in path.read_text(encoding="utf-8")


def test_load_config_ok(monkeypatch):
    monkeypatch.setenv("CML_HOST", "1.2.3.4")
    monkeypatch.setenv("CML_USERNAME", "admin")
    monkeypatch.setenv("CML_PASSWORD", "secret")
    monkeypatch.setenv("CML_VERIFY_SSL", "true")
    cfg = load_config(env_file="does-not-exist.env")
    assert isinstance(cfg, CMLConfig)
    assert cfg.host == "1.2.3.4"
    assert cfg.verify_ssl is True
    assert cfg.device_username == "cisco"


def test_load_config_missing(monkeypatch):
    for var in ("CML_HOST", "CML_USERNAME", "CML_PASSWORD"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(RuntimeError):
        load_config(env_file="does-not-exist.env")
