"""CLI tests."""

import json
from pathlib import Path

import pytest
from conftest import SPEC_DIR

from droplet_api.cli import main


def test_validate_ok(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate", str(SPEC_DIR / "presets" / "classic-ring.json")]) == 0
    assert capsys.readouterr().out.strip() == "valid"


def test_validate_invalid(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    f = tmp_path / "bad.json"
    f.write_text(json.dumps({"schema": 2}), encoding="utf-8")
    assert main(["validate", str(f)]) == 1
    assert "E_SCHEMA_VERSION" in capsys.readouterr().out


def test_validate_missing_file(tmp_path: Path) -> None:
    assert main(["validate", str(tmp_path / "nope.json")]) == 1


def test_usage_error_is_2() -> None:
    assert main(["bogus"]) == 2


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--version"]) == 0
    assert "0.1.0" in capsys.readouterr().out
