"""HTML report rendering via Jinja2."""
from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

TEMPLATES_DIR = Path(__file__).parent / "templates"


def _environment() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "htm", "xml", "j2"]),
    )


def render_report(context: dict) -> str:
    """Render the HTML report to a string."""
    template = _environment().get_template("report.html.j2")
    return template.render(**context)


def write_report(context: dict, path: str = "output/report.html") -> str:
    """Render the report and write it to ``path``; return the path."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_report(context), encoding="utf-8")
    return str(out)
