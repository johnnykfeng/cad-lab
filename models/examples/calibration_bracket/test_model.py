"""Tests for the calibration bracket."""

from pathlib import Path

from build123d import GeomType

from cadlib.loader import load_model_module
from cadlib.schema import load_spec
from cadlib.validators import assert_bounding_box, assert_valid_solid

MODEL_DIR = Path(__file__).parent
model = load_model_module(MODEL_DIR)
spec = load_spec(MODEL_DIR)


def test_part_is_valid_single_solid() -> None:
    """The bracket is a single valid solid."""
    assert_valid_solid(model.build(), expected_solids=1)


def test_bounding_box_matches_spec() -> None:
    """The bracket matches the bounding box declared in spec.yaml."""
    assert_bounding_box(model.build(), spec.bounding_box_mm, tol=0.5)


def test_has_four_mounting_holes() -> None:
    """Two holes in the base plus two in the wall, at M3 clearance diameter."""
    params = model.Params()
    part = model.build(params)
    expected_radius = (3.0 + params.hole_clearance) / 2
    holes = [
        f
        for f in part.faces().filter_by(GeomType.CYLINDER)
        if abs(f.radius - expected_radius) < 1e-3
    ]
    assert len(holes) == 4


def test_params_scale_bounding_box() -> None:
    """Changing parameters changes the geometry accordingly."""
    params = model.Params(width=50.0, wall_height=35.0)
    assert_bounding_box(model.build(params), (50.0, params.base_depth, 35.0), tol=0.5)
