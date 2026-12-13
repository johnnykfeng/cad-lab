"""Tests for cadlib.hardware.fasteners."""

import pytest

from cadlib.hardware import clearance_hole, heat_set_insert_hole, hex_nut_pocket


def test_clearance_hole_dimensions() -> None:
    """The M3 clearance cutter is 3.3 mm in diameter and extends along -Z."""
    box = clearance_hole("M3", clearance=0.3, depth=8).bounding_box()
    assert box.size.X == pytest.approx(3.3, abs=1e-3)
    assert box.min.Z == pytest.approx(-8)
    assert box.max.Z == pytest.approx(0)


def test_heat_set_insert_hole_dimensions() -> None:
    """The M3 heat-set cutter uses the 4.0 mm insert hole diameter."""
    box = heat_set_insert_hole("M3").bounding_box()
    assert box.size.X == pytest.approx(4.0, abs=1e-3)
    assert box.size.Z == pytest.approx(5.0)


def test_hex_nut_pocket_across_flats() -> None:
    """The nut pocket is 5.5 mm + clearance across the flats (Y direction)."""
    box = hex_nut_pocket("M3", clearance=0.2).bounding_box()
    assert box.size.Y == pytest.approx(5.7, abs=1e-3)
    assert box.max.Z == pytest.approx(0)


def test_unknown_size_raises() -> None:
    """Unknown fastener sizes raise ValueError."""
    with pytest.raises(ValueError):
        clearance_hole("M99")
