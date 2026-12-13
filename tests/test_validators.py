"""Tests for cadlib.validators."""

import pytest
from build123d import Box, BuildPart, Part

from cadlib.validators import assert_bounding_box, assert_valid_solid


def _box() -> Part:
    """Return a 10 x 20 x 30 mm box.

    Returns:
        The box solid.
    """
    with BuildPart() as part:
        Box(10, 20, 30)
    return part.part


def test_valid_solid_passes() -> None:
    """A simple box is a single valid solid."""
    assert_valid_solid(_box())


def test_wrong_solid_count_fails() -> None:
    """Mismatched solid counts raise AssertionError."""
    with pytest.raises(AssertionError):
        assert_valid_solid(_box(), expected_solids=2)


def test_bounding_box_tolerance() -> None:
    """Bounding box checks respect the tolerance."""
    assert_bounding_box(_box(), (10, 20, 30))
    with pytest.raises(AssertionError):
        assert_bounding_box(_box(), (10, 20, 35), tol=0.5)
