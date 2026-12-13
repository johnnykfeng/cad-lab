"""Reusable geometry assertions for model tests and the ``cad verify`` command."""

from __future__ import annotations

from collections.abc import Sequence

from build123d import Compound, Part


def assert_valid_solid(part: Part | Compound, expected_solids: int = 1) -> None:
    """Assert that a shape is valid and contains the expected number of solids.

    Args:
        part: The shape to check.
        expected_solids: Required solid count (default 1).

    Raises:
        AssertionError: If the shape is invalid or has the wrong solid count.
    """
    valid = part.is_valid  # property in build123d >= 0.10, method in older releases
    if callable(valid):
        valid = valid()
    assert valid, "Geometry is not valid (OCCT validity check failed)"
    count = len(part.solids())
    assert count == expected_solids, f"Expected {expected_solids} solid(s), found {count}"


def assert_bounding_box(
    part: Part | Compound, expected_xyz: Sequence[float], tol: float = 0.5
) -> None:
    """Assert the axis-aligned bounding box size matches expected X/Y/Z extents.

    Args:
        part: The shape to measure.
        expected_xyz: Expected (X, Y, Z) extents in millimeters.
        tol: Allowed absolute deviation per axis in millimeters.

    Raises:
        AssertionError: If any axis differs by more than ``tol``.
    """
    size = part.bounding_box().size
    actual = (size.X, size.Y, size.Z)
    for axis, got, want in zip("XYZ", actual, expected_xyz, strict=True):
        assert abs(got - want) <= tol, (
            f"Bounding box {axis}: expected {want:.3f} mm, got {got:.3f} mm (tol {tol} mm)"
        )
