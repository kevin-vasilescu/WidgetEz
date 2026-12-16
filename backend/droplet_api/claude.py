"""Claude provider using the Anthropic Messages API over HTTPS (standard library only)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any

from droplet_api.providers import ProviderError

DEFAULT_MODEL = "claude-sonnet-5-5"
API_URL = "https://api.anthropic.com/v1/messages"
TOOL_NAME = "emit_widget_spec"

SYSTEM_PROMPT = """You design small macOS widget layouts for a water tracker.
Call the emit_widget_spec tool exactly once. Its input is the widget spec and nothing else.
Spec v1: {"schema": 1, "name": <=40 chars, "family": small|medium|large, "background": color, "root": node}.
Nodes: text(text<=60 chars, style title|headline|body|caption|number, color, weight regular|medium|bold,
align leading|center|trailing), ring(value "progress" or 0..1, thickness 2..24, color, track, child),
bar(value, height 4..40, color, track), icon(symbol, size 8..64, color), vstack/hstack(children 1..8,
spacing 0..32, align), spacer, button(action, child).
Colors: primary, secondary, accent, water, success, warning, background, surface, track, or #RRGGBB.
Symbols: drop, drop.fill, flame.fill, star.fill, checkmark.circle.fill, plus.circle.fill,
cup.and.saucer.fill, figure.walk, heart.fill, sun.max.fill, moon.fill, bolt.fill.
Actions: log_small, log_glass, log_large, undo.
Text bindings: {{intake}} {{goal}} {{remaining}} {{percent}} {{streak}} {{glasses}}.
Limits: nesting depth at most 4 (root is 1), at most 24 nodes, no unknown keys.
Design: keep strong contrast between text and background, use one clear primary value,
and keep the hierarchy simple. Never encourage drinking beyond the daily goal."""

Transport = Callable[[dict[str, Any], str], dict[str, Any]]


def http_transport(payload: dict[str, Any], api_key: str) -> dict[str, Any]:
    """POST the payload to the Anthropic Messages API and return the parsed JSON reply."""
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "content-type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310
            data = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise ProviderError("request to the model provider failed") from exc
    if not isinstance(data, dict):
        raise ProviderError("unexpected reply from the model provider")
    return data


class ClaudeProvider:
    """Asks Claude for a widget spec through a forced tool call."""

    name = "claude"

    def __init__(self, api_key: str, model: str | None = None, transport: Transport | None = None) -> None:
        self._api_key = api_key
        self._model = model or DEFAULT_MODEL
        self._transport = transport or http_transport

    def generate(
        self, prompt: str, family: str, feedback: list[dict[str, str]] | None = None
    ) -> dict[str, Any]:
        """Return the tool input from the model, or an empty dict when no tool call came back."""
        text = f"Widget family: {family}.\nRequest: {prompt}"
        if feedback:
            lines = "\n".join(f"{e['code']} at {e['path']}: {e['message']}" for e in feedback)
            text += f"\nYour previous spec was rejected. Fix these errors:\n{lines}"
        payload: dict[str, Any] = {
            "model": self._model,
            "max_tokens": 2048,
            "system": SYSTEM_PROMPT,
            "tools": [
                {
                    "name": TOOL_NAME,
                    "description": "Emit the widget spec.",
                    "input_schema": {"type": "object"},
                }
            ],
            "tool_choice": {"type": "tool", "name": TOOL_NAME},
            "messages": [{"role": "user", "content": text}],
        }
        reply = self._transport(payload, self._api_key)
        for block in reply.get("content", []):
            if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == TOOL_NAME:
                tool_input = block.get("input")
                if isinstance(tool_input, dict):
                    return tool_input
        return {}
