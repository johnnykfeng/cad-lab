"""Pydantic schema used to validate each model's ``spec.yaml``."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field


class ModelSpec(BaseModel):
    """Metadata describing a CAD model and its manufacturing intent."""

    name: str
    category: str
    process: Literal["fdm", "resin", "cnc"]
    material: str
    status: Literal["idea", "wip", "printed", "verified"]
    bounding_box_mm: tuple[float, float, float]
    tags: list[str] = Field(default_factory=list)
    notes: str = ""


def load_spec(model_dir: str | Path) -> ModelSpec:
    """Load and validate ``spec.yaml`` from a model directory.

    Args:
        model_dir: Directory containing ``spec.yaml``.

    Returns:
        The validated :class:`ModelSpec`.

    Raises:
        FileNotFoundError: If ``spec.yaml`` does not exist.
        pydantic.ValidationError: If the contents do not match the schema.
    """
    spec_path = Path(model_dir) / "spec.yaml"
    if not spec_path.is_file():
        raise FileNotFoundError(f"Missing spec.yaml in {Path(model_dir)}")
    data = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
    return ModelSpec.model_validate(data)
