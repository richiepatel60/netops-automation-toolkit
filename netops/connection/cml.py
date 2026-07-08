"""CML controller access via the virl2_client SDK."""
from __future__ import annotations

from netops.utils.config import CMLConfig


def _normalize_url(host: str) -> str:
    """Ensure the controller address is a full URL for the SDK."""
    if host.startswith(("http://", "https://")):
        return host
    return f"https://{host}"


def get_client(config: CMLConfig):
    """Authenticate to the CML controller and return a ClientLibrary."""
    # Imported lazily so unit tests and non-CML commands don't require the SDK.
    from virl2_client import ClientLibrary

    return ClientLibrary(
        url=_normalize_url(config.host),
        username=config.username,
        password=config.password,
        ssl_verify=config.verify_ssl,
    )


def find_lab(client, lab_name: str):
    """Return the lab whose title matches ``lab_name``.

    Raises:
        LookupError: if no lab with that title exists.
    """
    for lab in client.all_labs():
        if lab.title == lab_name:
            return lab
    raise LookupError(f"No CML lab titled '{lab_name}' was found.")


def get_nodes(lab) -> list[dict]:
    """Return a normalized list of node info dicts for a lab."""
    return [
        {
            "label": node.label,
            "node_id": node.id,
            "node_definition": getattr(node, "node_definition", None),
            "state": getattr(node, "state", None),
        }
        for node in lab.nodes()
    ]