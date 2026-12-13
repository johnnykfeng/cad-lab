"""Parametric model template. Replace the placeholder block with real geometry."""

from dataclasses import dataclass

from build123d import Align, Box, BuildPart, Compound, Part


@dataclass
class Params:
    """All dimensions in millimeters."""

    width: float = 20.0
    depth: float = 20.0
    height: float = 10.0


def build(params: Params = Params()) -> Part | Compound:
    """Build the part.

    Args:
        params: Dimensions for the part (millimeters).

    Returns:
        The finished solid. Must remain headless-safe (no viewer calls).
    """
    with BuildPart() as part:
        Box(
            params.width,
            params.depth,
            params.height,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
    return part.part


if __name__ == "__main__":
    from ocp_vscode import show

    show(build())
