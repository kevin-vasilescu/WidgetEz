"""Hydration math tests; expectations come from spec/hydration_vectors.json."""

import math

import pytest
from conftest import load

from droplet_api.bindings import apply, resolve
from droplet_api.hydration import (
    State, floz_to_ml, format_volume, goal_ml, ml_to_floz, percent, progress, remaining,
)

V = load("hydration_vectors.json")


@pytest.mark.parametrize("c", V["goal"])
def test_goal(c: dict) -> None:  # type: ignore[type-arg]
    assert goal_ml(c["weightKg"], c["activityMinutes"]) == c["expected"]


def test_goal_override_wins() -> None:
    assert goal_ml(70, 0, override_ml=1800) == 1800


@pytest.mark.parametrize("weight", [0, -5, 301, math.nan, math.inf])
def test_goal_bad_weight(weight: float) -> None:
    with pytest.raises(ValueError):
        goal_ml(weight)


@pytest.mark.parametrize("minutes", [-1, 601])
def test_goal_bad_activity(minutes: float) -> None:
    with pytest.raises(ValueError):
        goal_ml(70, minutes)


def test_goal_bad_override() -> None:
    with pytest.raises(ValueError):
        goal_ml(70, 0, override_ml=100)


@pytest.mark.parametrize("c", V["ozToMl"])
def test_oz_to_ml(c: dict) -> None:  # type: ignore[type-arg]
    assert floz_to_ml(c["floz"]) == c["expected"]


def test_ml_to_floz() -> None:
    assert abs(ml_to_floz(250) - 8.4535) < 1e-3


@pytest.mark.parametrize("c", V["formatMetric"])
def test_format_metric(c: dict) -> None:  # type: ignore[type-arg]
    assert format_volume(c["ml"], "metric") == c["expected"]


@pytest.mark.parametrize("c", V["formatImperial"])
def test_format_imperial(c: dict) -> None:  # type: ignore[type-arg]
    assert format_volume(c["ml"], "imperial") == c["expected"]


def test_format_rounds_before_threshold() -> None:
    assert format_volume(999.5, "metric") == "1 L"


@pytest.mark.parametrize("c", V["progress"])
def test_progress(c: dict) -> None:  # type: ignore[type-arg]
    assert f"{percent(c['intake'], c['goal'])}%" == c["percent"]
    if "progress" in c:
        assert progress(c["intake"], c["goal"]) == c["progress"]
    if "remaining" in c:
        assert remaining(c["intake"], c["goal"]) == c["remaining"]


def test_bindings_metric_and_imperial() -> None:
    state = State(1225, 2450, 2, 5)
    assert resolve(state, "metric") == {
        "intake": "1.23 L", "goal": "2.45 L", "remaining": "1.23 L",
        "percent": "50%", "streak": "2", "glasses": "5",
    }
    imperial = resolve(state, "imperial")
    assert imperial["intake"] == "41.4 fl oz" and imperial["goal"] == "82.8 fl oz"
    assert apply("{{percent}} of {{goal}}", resolve(state, "metric")) == "50% of 2.45 L"


def test_properties_over_ranges() -> None:
    for ml in range(0, 6001, 7):
        assert 0.0 <= progress(ml, 2450) <= 1.0
    for kg in range(30, 200):
        goal = goal_ml(float(kg))
        assert goal % 50 == 0 and 1000 <= goal <= 6000
    percents = [percent(i, 2450) for i in range(0, 5000, 13)]
    assert percents == sorted(percents)
    liters = [float(format_volume(ml, "metric").split()[0]) for ml in range(1000, 6000, 5)]
    assert liters == sorted(liters)
