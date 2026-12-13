"""Starter tests: validity, solid count, and bounding box vs. spec.yaml."""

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
