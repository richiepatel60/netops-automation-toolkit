"""Environment-based configuration for the NetOps toolkit.

Credentials are read from a ``.env`` file (or the real process environment) so
that secrets never live in source code or in ``inventory.yaml``.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

REQUIRED_VARS = ("CML_HOST", "CML_USERNAME", "CML_PASSWORD")


@dataclass(frozen=True)
class CMLConfig:
    """Connection settings for a CML controller and its lab devices."""

    host: str
    username: str
    password: str
    verify_ssl: bool = False
    device_username: str = "cisco"
    device_password: str = "cisco"
    device_secret: str = "cisco"


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_config(env_file: str | Path = ".env") -> CMLConfig:
    """Load CML configuration from a ``.env`` file and/or the environment.

    Raises:
        RuntimeError: if any required variable is missing.
    """
    env_path = Path(env_file)
    if env_path.exists():
        load_dotenv(env_path)

    missing = [name for name in REQUIRED_VARS if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "Missing required environment variables: "
            f"{', '.join(missing)}. Copy .env.example to .env and fill it in."
        )

    return CMLConfig(
        host=os.environ["CML_HOST"],
        username=os.environ["CML_USERNAME"],
        password=os.environ["CML_PASSWORD"],
        verify_ssl=_as_bool(os.getenv("CML_VERIFY_SSL"), False),
        device_username=os.getenv("DEVICE_USERNAME", "cisco"),
        device_password=os.getenv("DEVICE_PASSWORD", "cisco"),
        device_secret=os.getenv("DEVICE_SECRET", "cisco"),
    )
