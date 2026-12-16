"""Gallery generation tests."""

import xml.etree.ElementTree as ET
from pathlib import Path

from droplet_api.cli import main
from droplet_api.gallery import build_gallery


def test_gallery_has_36_svgs_and_index(tmp_path: Path) -> None:
    names = build_gallery(tmp_path)
    svgs = [n for n in names if n.endswith(".svg")]
    assert len(svgs) == 36 and "index.html" in names
    for name in svgs:
        ET.fromstring((tmp_path / name).read_text(encoding="utf-8"))


def test_gallery_is_deterministic_and_has_no_external_requests(tmp_path: Path) -> None:
    first, second = tmp_path / "a", tmp_path / "b"
    build_gallery(first)
    build_gallery(second)
    for path in sorted(first.iterdir()):
        assert path.read_bytes() == (second / path.name).read_bytes()
    index = (first / "index.html").read_text(encoding="utf-8")
    assert "http://" not in index and "https://" not in index


def test_cli_gallery(tmp_path: Path) -> None:
    assert main(["gallery", "--out", str(tmp_path / "g")]) == 0
    assert (tmp_path / "g" / "classic-ring-half-dark.svg").exists()
