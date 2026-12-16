"""Pure hydration math, unit conversion and formatting."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

FL_OZ_ML = 29.5735295625
Units = Literal["metric", "imperial"]


def half_up(value: float) -> int:
    """Round to the nearest integer, halves going up."""
    return math.floor(value + 0.5)


def goal_ml(
    weight_kg: float,
    activity_minutes: float = 0,
    override_ml: int | None = None,
) -> int:
    """Compute the daily goal in ml.

    Args:
        weight_kg: Body weight, finite and in (0, 300].
        activity_minutes: Minutes of activity today, in [0, 600].
        override_ml: Optional user goal in [500, 6000] that wins when set.

    Returns:
        The goal, a multiple of 50 clamped to [1000, 6000], or the override.

    Raises:
        ValueError: If an input is out of range.
    """
    if override_ml is not None:
        if not 500 <= override_ml <= 6000:
            raise ValueError("override must be between 500 and 6000")
        return override_ml
    if not math.isfinite(weight_kg) or weight_kg <= 0 or weight_kg > 300:
        raise ValueError("weight must be finite and in (0, 300]")
    if not math.isfinite(activity_minutes) or activity_minutes < 0 or activity_minutes > 600:
        raise ValueError("activity must be in [0, 600]")
    raw = weight_kg * 35 + activity_minutes * 12
    rounded = math.ceil(round(raw / 50, 9)) * 50
    return max(1000, min(6000, rounded))


def floz_to_ml(floz: float) -> int:
    """Convert US fluid ounces to whole ml, halves up."""
    return half_up(floz * FL_OZ_ML)


def ml_to_floz(ml: float) -> float:
    """Convert ml to US fluid ounces."""
    return ml / FL_OZ_ML


def _trim(whole: int, frac: int, digits: int) -> str:
    text = f"{whole}.{frac:0{digits}d}".rstrip("0").rstrip(".")
    return text


def format_volume(ml: float, units: Units) -> str:
    """Format a volume for display.

    Args:
        ml: Volume in ml; rounded half up to a whole ml first.
        units: "metric" or "imperial".

    Returns:
        For example "800 ml", "1.23 L", "8.5 fl oz".
    """
    whole_ml = half_up(ml)
    if units == "metric":
        if whole_ml < 1000:
            return f"{whole_ml} ml"
        centiliters = (whole_ml + 5) // 10
        return _trim(centiliters // 100, centiliters % 100, 2) + " L"
    tenths = half_up(round(whole_ml / FL_OZ_ML * 10, 9))
    return _trim(tenths // 10, tenths % 10, 1) + " fl oz"


def progress(intake_ml: float, goal: float) -> float:
    """Return intake / goal capped to [0, 1]; 0 when the goal is 0."""
    if goal <= 0:
        return 0.0
    return min(1.0, max(0.0, intake_ml / goal))


def percent(intake_ml: float, goal: float) -> int:
    """Return the uncapped percentage, rounded half up."""
    if goal <= 0:
        return 0
    return half_up(round(intake_ml / goal * 100, 9))


def remaining(intake_ml: float, goal: float) -> float:
    """Return the ml left to reach the goal, never negative."""
    return max(0.0, goal - intake_ml)


@dataclass(frozen=True)
class State:
    """Snapshot of the day used to resolve text bindings."""

    intake_ml: int
    goal_ml: int
    streak: int
    glasses: int
