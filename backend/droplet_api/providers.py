"""Widget spec providers. Only the deterministic mock provider is implemented."""

from __future__ import annotations

import json
from importlib import resources
from typing import Any, Protocol


class Provider(Protocol):
    """Anything that can turn a prompt into a candidate spec."""

    name: str

    def generate(self, prompt: str, family: str) -> dict[str, Any]:
        """Return a candidate spec for the prompt."""
        ...


def load_preset(preset_id: str) -> dict[str, Any]:
    """Load a bundled preset by id, for example "classic-ring"."""
    path = resources.files("droplet_api").joinpath("data", "presets", f"{preset_id}.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


class MockProvider:
    """Keyword-driven provider that returns a bundled preset renamed from the prompt."""

    name = "mock"

    def generate(self, prompt: str, family: str) -> dict[str, Any]:
        """Pick a preset by keyword and rename it from the prompt."""
        text = prompt.lower()
        if "minimal" in text or "number" in text:
            preset_id = "minimal-number"
        elif "bar" in text:
            preset_id = "bar-medium"
        else:
            preset_id = "classic-ring"
        spec = load_preset(preset_id)
        spec["name"] = prompt.strip()[:40].strip().capitalize() or spec["name"]
        return spec
