"""Widget spec providers: the deterministic mock and the provider factory."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from importlib import resources
from typing import Any, Protocol


class ProviderError(Exception):
    """Raised when a provider cannot produce a reply (network or API failure)."""


class Provider(Protocol):
    """Anything that can turn a prompt into a candidate spec."""

    name: str

    def generate(
        self, prompt: str, family: str, feedback: list[dict[str, str]] | None = None
    ) -> dict[str, Any]:
        """Return a candidate spec for the prompt; feedback lists errors from a rejected try."""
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

    def generate(
        self, prompt: str, family: str, feedback: list[dict[str, str]] | None = None
    ) -> dict[str, Any]:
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


def make_provider(choice: str, env: Mapping[str, str] | None = None) -> Provider:
    """Build a provider by name: "mock", "claude" or "auto" (claude when a key is set).

    Raises:
        ProviderError: If "claude" is requested without ANTHROPIC_API_KEY.
    """
    from droplet_api.claude import ClaudeProvider

    environ = os.environ if env is None else env
    key = environ.get("ANTHROPIC_API_KEY", "")
    if choice == "auto":
        choice = "claude" if key else "mock"
    if choice == "claude":
        if not key:
            raise ProviderError("ANTHROPIC_API_KEY is not set")
        return ClaudeProvider(key, environ.get("DROPLET_MODEL") or None)
    return MockProvider()
