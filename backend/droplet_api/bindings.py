"""Resolve widget text bindings to display strings."""

from __future__ import annotations

from droplet_api.hydration import State, Units, format_volume, percent, remaining


def resolve(state: State, units: Units) -> dict[str, str]:
    """Return the display string for every allowed binding.

    Args:
        state: The day's intake, goal, streak and entry count.
        units: "metric" or "imperial".
    """
    return {
        "intake": format_volume(state.intake_ml, units),
        "goal": format_volume(state.goal_ml, units),
        "remaining": format_volume(remaining(state.intake_ml, state.goal_ml), units),
        "percent": f"{percent(state.intake_ml, state.goal_ml)}%",
        "streak": str(state.streak),
        "glasses": str(state.glasses),
    }


def apply(text: str, values: dict[str, str]) -> str:
    """Replace each {{name}} placeholder in text with its resolved value."""
    for name, value in values.items():
        text = text.replace("{{" + name + "}}", value)
    return text
