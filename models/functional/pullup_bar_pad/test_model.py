"""Tests for pullup_bar_pad: validity, solid count, bounding box, and notch."""

from pathlib import Path

from cadlib.loader import load_model_module
from cadlib.schema import load_spec
from cadlib.validators import assert_bounding_box, assert_valid_solid

MODEL_DIR = Path(__file__).parent
model = load_model_module(MODEL_DIR)
spec = load_spec(MODEL_DIR)


def test_part_is_valid_single_solid() -> None:
    """The built part is valid and a single solid."""
    assert_valid_solid(model.build(), expected_solids=1)


def test_bounding_box_matches_spec() -> None:
    """The built part matches the bounding box declared in spec.yaml."""
    assert_bounding_box(model.build(), spec.bounding_box_mm, tol=0.5)


def test_corner_notch_removes_volume() -> None:
    """Enabling the corner notch reduces part volume relative to no notch."""
    with_notch = model.build(model.Params())
    without_notch = model.build(model.Params(notch_depth=0.0, notch_width=0.0, notch_height=0.0))
    assert with_notch.volume < without_notch.volume
