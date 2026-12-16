"""Renderer tests: determinism, well-formed XML, contrast."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from conftest import SPEC_DIR

from droplet_api.cli import main
from droplet_api.palette import PALETTES, contrast, resolve_color
from droplet_api.render import STATES, render_svg

PRESETS = sorted((SPEC_DIR / "presets").glob("*.json"))


def spec_of(path: Path) -> dict:  # type: ignore[type-arg]
    return json.loads(path.read_text(encoding="utf-8"))  # type: ignore[no-any-return]


def text_colors(node: dict) -> list[str]:  # type: ignore[type-arg]
    found = [node.get("color", "primary")] if node["type"] == "text" else []
    for child in node.get("children", []):
        found += text_colors(child)
    if "child" in node:
        found += text_colors(node["child"])
    return found


@pytest.mark.parametrize("path", PRESETS, ids=lambda p: p.stem)
@pytest.mark.parametrize("state", list(STATES))
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_deterministic_and_well_formed(path: Path, state: str, theme: str) -> None:
    spec = spec_of(path)
    first = render_svg(spec, state, "metric", theme)
    assert first == render_svg(spec, state, "metric", theme)
    root = ET.fromstring(first)
    assert root.find("{http://www.w3.org/2000/svg}title") is not None
    assert root.find("{http://www.w3.org/2000/svg}desc") is not None


@pytest.mark.parametrize("path", PRESETS, ids=lambda p: p.stem)
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_text_contrast_at_least_4_5(path: Path, theme: str) -> None:
    spec = spec_of(path)
    background = resolve_color(spec["background"], theme)
    for token in text_colors(spec["root"]):
        assert contrast(resolve_color(token, theme), background) >= 4.5, (token, theme)


def test_palette_has_same_tokens_in_both_themes() -> None:
    assert PALETTES["light"].keys() == PALETTES["dark"].keys()


def test_imperial_text_appears() -> None:
    svg = render_svg(spec_of(SPEC_DIR / "presets" / "minimal-number.json"), "half", "imperial", "light")
    assert "41.4 fl oz" in svg


def test_cli_render(tmp_path: Path) -> None:
    out = tmp_path / "x.svg"
    code = main(["render", str(SPEC_DIR / "presets" / "classic-ring.json"), "--state", "half",
                 "--theme", "dark", "--out", str(out)])
    assert code == 0 and ET.fromstring(out.read_text(encoding="utf-8")).tag.endswith("svg")


def test_cli_render_rejects_invalid(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{}", encoding="utf-8")
    assert main(["render", str(bad), "--out", str(tmp_path / "o.svg")]) == 1
