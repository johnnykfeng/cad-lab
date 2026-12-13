"""Tests for cadlib.schema."""

import pytest
from pydantic import ValidationError

from cadlib.schema import ModelSpec, load_spec

VALID = {
    "name": "widget",
    "category": "demo",
    "process": "fdm",
    "material": "PETG",
    "status": "idea",
    "bounding_box_mm": [10, 20, 30],
}


def test_valid_spec_defaults() -> None:
    """Optional fields default to empty values."""
    spec = ModelSpec.model_validate(VALID)
    assert spec.tags == []
    assert spec.notes == ""
    assert spec.bounding_box_mm == (10, 20, 30)


def test_invalid_process_rejected() -> None:
    """Unknown manufacturing processes fail validation."""
    with pytest.raises(ValidationError):
        ModelSpec.model_validate({**VALID, "process": "laser"})


def test_load_spec_missing_file(tmp_path) -> None:
    """A missing spec.yaml raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_spec(tmp_path)
