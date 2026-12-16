"""Generate the preview gallery: one SVG per preset, state and theme, plus a self-contained index."""

from __future__ import annotations

import json
from html import escape
from importlib import resources
from pathlib import Path

from droplet_api.render import STATES, render_svg

THEMES = ("light", "dark")
PROMPTS = {
    "bar-medium": "a progress bar",
    "classic-ring": "a classic progress ring",
    "dashboard-large": "a large dashboard with ring, bar and streak",
    "glass-buttons": "quick log buttons for small, glass and large, with undo",
    "minimal-number": "minimal dark number widget",
    "streak-focus": "a widget that celebrates my streak",
}


def _presets() -> dict[str, dict[str, object]]:
    folder = resources.files("droplet_api").joinpath("data", "presets")
    result: dict[str, dict[str, object]] = {}
    for item in sorted(folder.iterdir(), key=lambda p: p.name):
        if item.name.endswith(".json"):
            result[item.name[: -len(".json")]] = json.loads(item.read_text(encoding="utf-8"))
    return result


def build_gallery(out: Path) -> list[str]:
    """Write every gallery file into out and return the file names, sorted.

    Args:
        out: Target directory; created when missing.
    """
    out.mkdir(parents=True, exist_ok=True)
    names: list[str] = []
    sections: list[str] = []
    for preset_id, spec in _presets().items():
        figures: list[str] = []
        for state in STATES:
            for theme in THEMES:
                name = f"{preset_id}-{state}-{theme}.svg"
                svg = render_svg(spec, state, "metric", theme)  # type: ignore[arg-type]
                (out / name).write_text(svg, encoding="utf-8", newline="\n")
                names.append(name)
                label = f"{spec['name']}, {state} state, {theme} theme"
                figures.append(
                    f'<figure><img src="{name}" alt="{escape(label)}"><figcaption>{state}, {theme}</figcaption></figure>'
                )
        snippet = escape(json.dumps(spec, indent=2))
        sections.append(
            f"<section><h2>{escape(str(spec['name']))}</h2>"
            f"<p>Example prompt: <em>{escape(PROMPTS.get(preset_id, preset_id))}</em></p>"
            f'<div class="row">{"".join(figures)}</div>'
            f"<details><summary>Spec</summary><pre>{snippet}</pre></details></section>"
        )
    page = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>WidgetEz widget gallery</title>"
        "<style>body{font-family:Helvetica,Arial,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;"
        "color:#111827;background:#ffffff}h1,h2{margin-bottom:.25rem}.row{display:flex;flex-wrap:wrap;gap:12px}"
        "figure{margin:0}figcaption{font-size:.85rem;color:#4b5563}pre{background:#f3f4f6;padding:1rem;overflow:auto}"
        "</style></head><body><h1>WidgetEz widget gallery</h1>"
        "<p>Approximate SVG previews of the built-in widget specs, not pixel-exact SwiftUI renderings. "
        "This is a habit tracker, not medical advice.</p>" + "".join(sections) + "</body></html>\n"
    )
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    names.append("index.html")
    return sorted(names)
