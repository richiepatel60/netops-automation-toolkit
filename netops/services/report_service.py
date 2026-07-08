"""Report generation workflow: turn validation results into an HTML report."""
from __future__ import annotations

from datetime import datetime, timezone

from netops.reports.html import write_report
from netops.services.validator_service import run as run_validation
from netops.validators.base import Status


def build_context(validation: dict) -> dict:
    """Shape validation results into the template context (pure function)."""
    counts = {"PASS": 0, "WARNING": 0, "FAIL": 0}
    devices = []
    for dev in validation["devices"]:
        rows = []
        for result in dev["results"]:
            status = result.status.value if isinstance(result.status, Status) else str(result.status)
            counts[status] = counts.get(status, 0) + 1
            rows.append(
                {
                    "category": result.category,
                    "name": result.name,
                    "status": status,
                    "message": result.message,
                }
            )
        devices.append({"label": dev["label"], "role": dev["role"], "results": rows})

    overall = "CRITICAL" if counts["FAIL"] else ("WARNING" if counts["WARNING"] else "HEALTHY")
    return {
        "lab_name": validation["lab_name"],
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "summary": {**counts, "overall": overall},
        "devices": devices,
    }


def generate(validation=None, output_path="output/report.html", **kwargs) -> str:
    """Build the report context and write the HTML report; return its path."""
    validation = validation if validation is not None else run_validation(**kwargs)
    return write_report(build_context(validation), output_path)
