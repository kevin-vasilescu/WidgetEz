"""Widget spec v1 validator. Works on parsed JSON so unknown keys are detected."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any

TOKENS = frozenset(
    {"primary", "secondary", "accent", "water", "success", "warning", "background", "surface", "track"}
)
SYMBOLS = frozenset(
    {
        "drop", "drop.fill", "flame.fill", "star.fill", "checkmark.circle.fill",
        "plus.circle.fill", "cup.and.saucer.fill", "figure.walk", "heart.fill",
        "sun.max.fill", "moon.fill", "bolt.fill",
    }
)
ACTIONS = frozenset({"log_small", "log_glass", "log_large", "undo"})
BINDINGS = frozenset({"intake", "goal", "remaining", "percent", "streak", "glasses"})
FAMILIES = frozenset({"small", "medium", "large"})
STYLES = frozenset({"title", "headline", "body", "caption", "number"})
WEIGHTS = frozenset({"regular", "medium", "bold"})
ALIGNS = frozenset({"leading", "center", "trailing"})

MAX_ERRORS = 20
MAX_DEPTH = 4
MAX_NODES = 24
MAX_TEXT = 60
MAX_NAME = 40

_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
_PLACEHOLDER = re.compile(r"\{\{([^{}]*)\}\}")

_NODE_KEYS: dict[str, frozenset[str]] = {
    "text": frozenset({"type", "text", "style", "color", "weight", "align"}),
    "ring": frozenset({"type", "value", "thickness", "color", "track", "child"}),
    "bar": frozenset({"type", "value", "height", "color", "track"}),
    "icon": frozenset({"type", "symbol", "size", "color"}),
    "vstack": frozenset({"type", "children", "spacing", "align"}),
    "hstack": frozenset({"type", "children", "spacing", "align"}),
    "spacer": frozenset({"type"}),
    "button": frozenset({"type", "action", "child"}),
}
_TOP_KEYS = frozenset({"schema", "name", "family", "background", "root"})


@dataclass(frozen=True)
class SpecError:
    """One validation problem."""

    code: str
    path: str
    message: str

    def as_dict(self) -> dict[str, str]:
        """Return the error as a JSON-ready dict."""
        return {"code": self.code, "path": self.path, "message": self.message}


@dataclass
class _Ctx:
    errors: list[SpecError] = field(default_factory=list)
    count: int = 0

    def add(self, code: str, path: str, message: str) -> None:
        self.errors.append(SpecError(code, path, message))


def _join(path: str, key: str) -> str:
    return f"{path}.{key}" if path else key


def _is_num(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _color(ctx: _Ctx, obj: dict[str, Any], key: str, path: str, required: bool = False) -> None:
    here = _join(path, key)
    if key not in obj:
        if required:
            ctx.add("E_REQUIRED", here, f"{key} is required")
        return
    value = obj[key]
    if not isinstance(value, str):
        ctx.add("E_TYPE", here, "color must be a string")
    elif value not in TOKENS and not _HEX.match(value):
        ctx.add("E_COLOR", here, "color must be a token or #RRGGBB")


def _number(ctx: _Ctx, obj: dict[str, Any], key: str, path: str, lo: float, hi: float) -> None:
    if key not in obj:
        return
    here = _join(path, key)
    value = obj[key]
    if not _is_num(value):
        ctx.add("E_TYPE", here, f"{key} must be a number")
    elif not lo <= value <= hi:
        ctx.add("E_RANGE", here, f"{key} must be between {lo:g} and {hi:g}")


def _enum(ctx: _Ctx, obj: dict[str, Any], key: str, path: str, allowed: frozenset[str]) -> None:
    if key not in obj:
        return
    here = _join(path, key)
    value = obj[key]
    if not isinstance(value, str):
        ctx.add("E_TYPE", here, f"{key} must be a string")
    elif value not in allowed:
        ctx.add("E_RANGE", here, f"{key} must be one of {sorted(allowed)}")


def _value(ctx: _Ctx, obj: dict[str, Any], path: str) -> None:
    here = _join(path, "value")
    if "value" not in obj:
        ctx.add("E_REQUIRED", here, "value is required")
        return
    value = obj["value"]
    if isinstance(value, str):
        if value != "progress":
            ctx.add("E_RANGE", here, 'value must be "progress" or a number from 0 to 1')
    elif _is_num(value):
        if not 0 <= value <= 1:
            ctx.add("E_RANGE", here, "value must be between 0 and 1")
    else:
        ctx.add("E_TYPE", here, "value must be a string or a number")


def _text(ctx: _Ctx, obj: dict[str, Any], path: str) -> None:
    here = _join(path, "text")
    if "text" not in obj:
        ctx.add("E_REQUIRED", here, "text is required")
        return
    value = obj["text"]
    if not isinstance(value, str):
        ctx.add("E_TYPE", here, "text must be a string")
        return
    if len(value) > MAX_TEXT:
        ctx.add("E_TEXT_LENGTH", here, f"text must be at most {MAX_TEXT} characters")
    for match in _PLACEHOLDER.finditer(value):
        if match.group(1) not in BINDINGS:
            ctx.add("E_BINDING", here, f"unknown binding {match.group(1)!r}")
            break


def _child(ctx: _Ctx, obj: dict[str, Any], path: str, depth: int, required: bool) -> None:
    here = _join(path, "child")
    if "child" in obj:
        _node(ctx, obj["child"], here, depth + 1)
    elif required:
        ctx.add("E_REQUIRED", here, "child is required")


def _node(ctx: _Ctx, node: Any, path: str, depth: int) -> None:
    ctx.count += 1
    if not isinstance(node, dict):
        ctx.add("E_TYPE", path, "node must be an object")
        return
    if depth > MAX_DEPTH:
        ctx.add("E_DEPTH", path, f"nesting deeper than {MAX_DEPTH} levels")
        return
    if "type" not in node:
        ctx.add("E_REQUIRED", _join(path, "type"), "type is required")
        return
    kind = node["type"]
    if not isinstance(kind, str) or kind not in _NODE_KEYS:
        ctx.add("E_UNKNOWN_TYPE", _join(path, "type"), "unknown node type")
        return
    for key in node:
        if key not in _NODE_KEYS[kind]:
            ctx.add("E_UNKNOWN_KEY", _join(path, key), f"unknown key {key!r}")
    if kind == "text":
        _text(ctx, node, path)
        _enum(ctx, node, "style", path, STYLES)
        _enum(ctx, node, "weight", path, WEIGHTS)
        _enum(ctx, node, "align", path, ALIGNS)
        _color(ctx, node, "color", path)
    elif kind in ("ring", "bar"):
        _value(ctx, node, path)
        if kind == "ring":
            _number(ctx, node, "thickness", path, 2, 24)
            _child(ctx, node, path, depth, required=False)
        else:
            _number(ctx, node, "height", path, 4, 40)
        _color(ctx, node, "color", path)
        _color(ctx, node, "track", path)
    elif kind == "icon":
        here = _join(path, "symbol")
        symbol = node.get("symbol")
        if "symbol" not in node:
            ctx.add("E_REQUIRED", here, "symbol is required")
        elif not isinstance(symbol, str) or symbol not in SYMBOLS:
            ctx.add("E_SYMBOL", here, "symbol is not in the allow-list")
        _number(ctx, node, "size", path, 8, 64)
        _color(ctx, node, "color", path)
    elif kind in ("vstack", "hstack"):
        _stack(ctx, node, path, depth)
    elif kind == "button":
        here = _join(path, "action")
        if "action" not in node:
            ctx.add("E_REQUIRED", here, "action is required")
        elif not isinstance(node["action"], str) or node["action"] not in ACTIONS:
            ctx.add("E_ACTION", here, "action is not in the allow-list")
        _child(ctx, node, path, depth, required=True)


def _stack(ctx: _Ctx, node: dict[str, Any], path: str, depth: int) -> None:
    here = _join(path, "children")
    children = node.get("children")
    if "children" not in node:
        ctx.add("E_REQUIRED", here, "children is required")
    elif not isinstance(children, list):
        ctx.add("E_TYPE", here, "children must be an array")
    else:
        if not 1 <= len(children) <= 8:
            ctx.add("E_RANGE", here, "children must contain 1 to 8 nodes")
        for index, item in enumerate(children):
            _node(ctx, item, f"{here}[{index}]", depth + 1)
    _number(ctx, node, "spacing", path, 0, 32)
    _enum(ctx, node, "align", path, ALIGNS)


def validate(spec: Any) -> list[SpecError]:
    """Validate a parsed widget spec.

    Args:
        spec: The parsed JSON value.

    Returns:
        Up to 20 errors sorted by (path, code). An empty list means the spec is valid.
    """
    ctx = _Ctx()
    if not isinstance(spec, dict):
        ctx.add("E_TYPE", "$", "spec must be an object")
        return ctx.errors
    for key in spec:
        if key not in _TOP_KEYS:
            ctx.add("E_UNKNOWN_KEY", key, f"unknown key {key!r}")
    if "schema" not in spec:
        ctx.add("E_REQUIRED", "schema", "schema is required")
    elif isinstance(spec["schema"], bool) or spec["schema"] != 1:
        ctx.add("E_SCHEMA_VERSION", "schema", "only schema version 1 is supported")
    name = spec.get("name")
    if "name" not in spec:
        ctx.add("E_REQUIRED", "name", "name is required")
    elif not isinstance(name, str):
        ctx.add("E_TYPE", "name", "name must be a string")
    elif not 1 <= len(name) <= MAX_NAME:
        ctx.add("E_TEXT_LENGTH", "name", f"name must be 1 to {MAX_NAME} characters")
    if "family" not in spec:
        ctx.add("E_REQUIRED", "family", "family is required")
    elif not isinstance(spec["family"], str) or spec["family"] not in FAMILIES:
        ctx.add("E_FAMILY", "family", "family must be small, medium or large")
    _color(ctx, spec, "background", "", required=True)
    if "root" not in spec:
        ctx.add("E_REQUIRED", "root", "root is required")
    else:
        _node(ctx, spec["root"], "root", 1)
        if ctx.count > MAX_NODES:
            ctx.add("E_COUNT", "root", f"more than {MAX_NODES} nodes")
    return sorted(ctx.errors, key=lambda e: (e.path, e.code))[:MAX_ERRORS]
