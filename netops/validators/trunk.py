"""Trunk validation.

``show interfaces trunk`` has no ntc_templates parser, so we scan the raw text
for per-port trunk status in the first section of the output.
"""
from __future__ import annotations

from netops.validators.base import Result, Status, get_raw

CATEGORY = "Trunks"


def validate(collected: dict) -> list[Result]:
    raw = get_raw(collected, "show interfaces trunk")
    if not raw.strip():
        return []  # no trunks configured -> stay silent

    results: list[Result] = []
    trunking = 0
    for line in raw.splitlines():
        low = line.lower().strip()
        if not low or low.startswith("port"):
            continue
        if "not-trunking" in low:
            port = line.split()[0]
            results.append(Result(CATEGORY, port, Status.FAIL, f"{port} is not-trunking."))
        elif "trunking" in low:
            trunking += 1

    if trunking == 0 and not results:
        return []

    if not any(r.status is Status.FAIL for r in results):
        results.append(
            Result(CATEGORY, "trunks", Status.PASS, f"{trunking} trunk port(s) trunking.")
        )
    return results
