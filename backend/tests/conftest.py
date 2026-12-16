"""Shared test helpers."""

import json
from pathlib import Path
from typing import Any

SPEC_DIR = Path(__file__).resolve().parents[2] / "spec"


def load(name: str) -> Any:
    """Load a JSON file from the shared spec directory."""
    return json.loads((SPEC_DIR / name).read_text(encoding="utf-8"))
