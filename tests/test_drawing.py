"""Tests for SVG technical drawing generation and model export integration."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from build123d import Box

from cadlib.drawing import export_technical_drawing
from cadlib.exporters import export_model


def test_export_technical_drawing_creates_valid_svg(tmp_path: Path) -> None:
    """Technical drawing export writes a valid, non-empty SVG with expected layers."""
    part = Box(50, 25, 30)
    svg_path = export_technical_drawing(part, tmp_path / "bracket.svg", title="Bracket")

    assert svg_path.is_file()
    content = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(content)
    assert root.tag.endswith("svg")
    assert 'id="visible"' in content
    assert 'id="annotations"' in content


def test_export_technical_drawing_handles_small_and_large_parts(tmp_path: Path) -> None:
    """Auto-scaling succeeds for both very small and very large bounding boxes."""
    for name, dims in (("tiny", (8, 5, 4)), ("huge", (450, 220, 180))):
        part = Box(*dims)
        svg_path = export_technical_drawing(part, tmp_path / f"{name}.svg", title=name)
        assert svg_path.is_file()
        root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
        assert root.tag.endswith("svg")


def test_export_model_includes_svg(tmp_path: Path) -> None:
    """``export_model`` writes STEP, 3MF, and SVG technical drawing artifacts."""
    part = Box(40, 20, 15)
    written = export_model(part, tmp_path, "sample_block")

    assert set(written.keys()) == {"step", "3mf", "svg"}
    for path in written.values():
        assert path.is_file()
        assert path.stat().st_size > 0
