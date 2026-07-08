"""Tests for the validators and the per-device validation runner."""
from netops.validators import validate_device
from netops.validators.base import Status
from netops.validators import cdp, interfaces, ospf, stp, trunk, vlan


def _collected(parsed=None, raw=None):
    return {"parsed": parsed or {}, "raw": raw or {}}


# --- interfaces -----------------------------------------------------------

def test_interfaces_all_up_passes():
    collected = _collected(parsed={"show ip interface brief": [
        {"interface": "Gi0/0", "status": "up", "proto": "up"},
    ]})
    results = interfaces.validate(collected)
    assert [r.status for r in results] == [Status.PASS]


def test_interfaces_up_down_fails():
    collected = _collected(parsed={"show ip interface brief": [
        {"interface": "Gi0/0", "status": "up", "proto": "down"},
        {"interface": "Gi0/1", "status": "administratively down", "proto": "down"},
    ]})
    results = interfaces.validate(collected)
    assert any(r.status is Status.FAIL and "Gi0/0" in r.name for r in results)
    # admin-down interface must not produce a failure
    assert not any("Gi0/1" in r.name for r in results)


# --- vlan -----------------------------------------------------------------

def test_vlan_active_passes():
    collected = _collected(parsed={"show vlan brief": [
        {"vlan_id": "10", "vlan_name": "USERS", "status": "active"},
    ]})
    results = vlan.validate(collected)
    assert [r.status for r in results] == [Status.PASS]


def test_vlan_suspended_warns():
    collected = _collected(parsed={"show vlan brief": [
        {"vlan_id": "999", "vlan_name": "DEAD", "status": "suspended"},
    ]})
    results = vlan.validate(collected)
    assert any(r.status is Status.WARN for r in results)


# --- trunk (raw text) -----------------------------------------------------

def test_trunk_trunking_passes():
    raw = ("Port      Mode  Encapsulation  Status     Native vlan\n"
           "Gi0/1     on    802.1q         trunking   1\n")
    results = trunk.validate(_collected(raw={"show interfaces trunk": raw}))
    assert [r.status for r in results] == [Status.PASS]


def test_trunk_not_trunking_fails():
    raw = ("Port      Mode  Encapsulation  Status        Native vlan\n"
           "Gi0/1     on    802.1q         not-trunking  1\n")
    results = trunk.validate(_collected(raw={"show interfaces trunk": raw}))
    assert any(r.status is Status.FAIL for r in results)


def test_trunk_absent_is_silent():
    assert trunk.validate(_collected()) == []


# --- ospf -----------------------------------------------------------------

def test_ospf_full_passes():
    collected = _collected(
        parsed={"show ip ospf neighbor": [{"neighbor_id": "2.2.2.2", "state": "FULL/DR"}]},
        raw={"show ip ospf neighbor": "Neighbor ID ...\n2.2.2.2 FULL/DR"},
    )
    results = ospf.validate(collected)
    assert [r.status for r in results] == [Status.PASS]


def test_ospf_stuck_state_fails():
    collected = _collected(
        parsed={"show ip ospf neighbor": [{"neighbor_id": "2.2.2.2", "state": "EXSTART"}]},
        raw={"show ip ospf neighbor": "Neighbor ID ...\n2.2.2.2 EXSTART"},
    )
    results = ospf.validate(collected)
    assert any(r.status is Status.FAIL for r in results)


def test_ospf_not_configured_is_silent():
    assert ospf.validate(_collected()) == []


# --- stp ------------------------------------------------------------------

def test_stp_forwarding_passes():
    collected = _collected(parsed={"show spanning-tree": [
        {"vlan_id": "1", "interface": "Gi0/1", "status": "FWD"},
    ]})
    results = stp.validate(collected)
    assert [r.status for r in results] == [Status.PASS]


# --- cdp ------------------------------------------------------------------

def test_cdp_neighbors_passes():
    collected = _collected(parsed={"show cdp neighbors": [
        {"neighbor_name": "SW1"},
    ]})
    results = cdp.validate(collected)
    assert [r.status for r in results] == [Status.PASS]


def test_cdp_none_warns():
    results = cdp.validate(_collected())
    assert [r.status for r in results] == [Status.WARN]


# --- runner ---------------------------------------------------------------

def test_validate_device_routes_by_role():
    router_device = {
        "role": "router",
        "parsed": {"show ip interface brief": [{"interface": "Gi0/0", "status": "up", "proto": "up"}]},
        "raw": {},
    }
    categories = {r.category for r in validate_device(router_device)}
    assert "Interfaces" in categories
    # switch-only validators must not run for a router
    assert "VLANs" not in categories
