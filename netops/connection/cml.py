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
    import logging

    from virl2_client import ClientLibrary

    # The SDK logs "SSL Verification disabled" on every call when verification is
    # off (expected for lab controllers with self-signed certs); quiet it so it
    # doesn't surface as an error banner in shells.
    if not config.verify_ssl:
        logging.getLogger("virl2_client").setLevel(logging.ERROR)

    return ClientLibrary(
        url=_normalize_url(config.host),
        username=config.username,
        password=config.password,
        ssl_verify=config.verify_ssl,
    )


def find_lab(client, lab_name: str):
    """Return the lab whose title or id matches ``lab_name``.

    Uses ``show_all=True`` so labs are found regardless of which user owns
    them (needed on shared/admin controllers).

    Raises:
        LookupError: if no matching lab exists.
    """
    for lab in client.all_labs(show_all=True):
        if lab.title == lab_name or lab.id == lab_name:
            return lab
    raise LookupError(f"No CML lab matching '{lab_name}' (by title or id) was found.")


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