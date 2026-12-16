"""Claude provider tests with a fake transport; no network."""

from typing import Any

import pytest

from droplet_api.claude import DEFAULT_MODEL, TOOL_NAME, ClaudeProvider
from droplet_api.providers import MockProvider, ProviderError, make_provider

SPEC = {"schema": 1, "name": "Ok", "family": "small", "background": "surface",
        "root": {"type": "text", "text": "{{percent}}"}}


def fake(reply: dict[str, Any], seen: list[dict[str, Any]]) -> Any:
    def transport(payload: dict[str, Any], key: str) -> dict[str, Any]:
        seen.append({"payload": payload, "key": key})
        return reply
    return transport


def test_forces_tool_call_and_returns_tool_input() -> None:
    seen: list[dict[str, Any]] = []
    reply = {"content": [{"type": "text", "text": "hi"},
                         {"type": "tool_use", "name": TOOL_NAME, "input": SPEC}]}
    out = ClaudeProvider("k", transport=fake(reply, seen)).generate("blue ring", "small")
    assert out == SPEC
    payload = seen[0]["payload"]
    assert payload["tool_choice"] == {"type": "tool", "name": TOOL_NAME}
    assert payload["model"] == DEFAULT_MODEL and seen[0]["key"] == "k"
    assert "blue ring" in payload["messages"][0]["content"]


def test_no_tool_call_returns_empty() -> None:
    reply = {"content": [{"type": "text", "text": "sorry"}]}
    assert ClaudeProvider("k", transport=fake(reply, [])).generate("x", "small") == {}


def test_feedback_is_sent_back() -> None:
    seen: list[dict[str, Any]] = []
    fb = [{"code": "E_COLOR", "path": "background", "message": "bad"}]
    ClaudeProvider("k", "m1", fake({"content": []}, seen)).generate("x", "small", fb)
    assert "E_COLOR at background" in seen[0]["payload"]["messages"][0]["content"]
    assert seen[0]["payload"]["model"] == "m1"


def test_make_provider_choices() -> None:
    assert isinstance(make_provider("auto", {}), MockProvider)
    assert make_provider("auto", {"ANTHROPIC_API_KEY": "k"}).name == "claude"
    assert make_provider("mock", {"ANTHROPIC_API_KEY": "k"}).name == "mock"
    with pytest.raises(ProviderError):
        make_provider("claude", {})
