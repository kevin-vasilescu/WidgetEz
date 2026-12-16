"""Validator tests driven by the shared vectors."""

import pytest
from conftest import SPEC_DIR, load

from droplet_api.validator import validate

CASES = load("vectors.json")["cases"]


def test_vector_file_has_at_least_30_cases() -> None:
    assert len(CASES) >= 30


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_vector(case: dict) -> None:  # type: ignore[type-arg]
    got = [[e.code, e.path] for e in validate(case["spec"])]
    assert got == case["errors"]


@pytest.mark.parametrize("path", sorted((SPEC_DIR / "presets").glob("*.json")), ids=lambda p: p.stem)
def test_presets_are_valid(path) -> None:  # type: ignore[no-untyped-def]
    import json

    assert validate(json.loads(path.read_text(encoding="utf-8"))) == []


def test_error_cap_is_20() -> None:
    spec = {"schema": 1, "name": "T", "family": "small", "background": "surface",
            "root": {"type": "vstack", "children": [{"type": "text", "text": "x", "color": "q"}] * 8}}
    spec["extra"] = 1
    many = {f"k{i}": 1 for i in range(30)}
    assert len(validate({**spec, **many})) == 20


def test_errors_sorted_and_never_raises() -> None:
    for junk in (None, 1, "x", [], {}, {"root": []}, {"root": {"type": 5}}):
        errors = validate(junk)
        assert errors == sorted(errors, key=lambda e: (e.path, e.code))


def test_bundled_presets_match_spec_presets() -> None:
    from droplet_api.providers import load_preset

    for path in (SPEC_DIR / "presets").glob("*.json"):
        bundled = path.parents[2] / "backend" / "droplet_api" / "data" / "presets" / path.name
        assert bundled.read_bytes() == path.read_bytes()
        assert load_preset(path.stem)["schema"] == 1
