"""Regression: unhashable JSON values must produce errors, never exceptions."""

from droplet_api.validator import validate


def test_unhashable_values_do_not_raise() -> None:
    base = {"schema": 1, "name": "T", "family": "small", "background": "surface"}
    for root in (
        {"type": "button", "action": ["undo"], "child": {"type": "spacer"}},
        {"type": "icon", "symbol": {"a": 1}},
        {"type": ["text"]},
        {"type": "text", "text": "x", "color": [1], "style": {}},
    ):
        assert validate({**base, "root": root}) != []
