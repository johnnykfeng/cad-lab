"""Fastener cutter primitives for subtracting from parts.

Every helper returns a solid "cutter" whose axis is Z. The cutter starts at the
origin plane (Z = 0) and extends downward to Z = -depth, so it can be placed on a
face with ``Pos(x, y, z_face) * cutter`` and subtracted from the part. Rotate it
(for example ``Rot(X=90)``) to cut along another axis.

All dimensions are in millimeters.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from build123d import Align, BuildPart, BuildSketch, Cylinder, Part, RegularPolygon, extrude


@dataclass(frozen=True)
class FastenerSpec:
    """Nominal metric hardware dimensions for one screw size."""

    thread_diameter: float
    nut_across_flats: float
    nut_thickness: float
    insert_hole_diameter: float
    insert_depth: float


# Nominal ISO metric dimensions; heat-set values follow typical brass insert specs.
FASTENERS: dict[str, FastenerSpec] = {
    "M2": FastenerSpec(2.0, 4.0, 1.6, 3.2, 3.0),
    "M2.5": FastenerSpec(2.5, 5.0, 2.0, 3.6, 4.0),
    "M3": FastenerSpec(3.0, 5.5, 2.4, 4.0, 5.0),
    "M4": FastenerSpec(4.0, 7.0, 3.2, 5.6, 6.0),
    "M5": FastenerSpec(5.0, 8.0, 4.0, 6.4, 7.0),
}


def _spec(size: str) -> FastenerSpec:
    """Look up a fastener spec by name.

    Args:
        size: Fastener designation such as ``"M3"``.

    Returns:
        The matching :class:`FastenerSpec`.

    Raises:
        ValueError: If the size is not in :data:`FASTENERS`.
    """
    try:
        return FASTENERS[size]
    except KeyError:
        raise ValueError(
            f"Unknown fastener size {size!r}; choose from {sorted(FASTENERS)}"
        ) from None


def _cylinder_cutter(radius: float, depth: float) -> Part:
    """Build a Z-axis cylinder spanning Z = -depth .. 0 in an isolated builder.

    Using a private ``BuildPart`` stops the cylinder from being added to a caller's
    active builder context.

    Args:
        radius: Cylinder radius.
        depth: Cylinder length along -Z.

    Returns:
        The cylinder solid.
    """
    with BuildPart() as cutter:
        Cylinder(radius=radius, height=depth, align=(Align.CENTER, Align.CENTER, Align.MAX))
    return cutter.part


def clearance_hole(size: str = "M3", clearance: float = 0.3, depth: float = 10.0) -> Part:
    """Create a cylindrical clearance-hole cutter.

    Args:
        size: Fastener designation (e.g. ``"M3"``).
        clearance: Extra diameter added to the nominal thread diameter.
        depth: Cutter length along -Z from the origin plane.

    Returns:
        A cylinder solid spanning Z = -depth .. 0.
    """
    spec = _spec(size)
    return _cylinder_cutter((spec.thread_diameter + clearance) / 2, depth)


def heat_set_insert_hole(size: str = "M3", depth: float | None = None) -> Part:
    """Create a heat-set insert pocket cutter.

    Args:
        size: Fastener designation (e.g. ``"M3"``).
        depth: Pocket depth along -Z. Defaults to ``FastenerSpec.insert_depth``.

    Returns:
        A cylinder solid spanning Z = -depth .. 0.
    """
    spec = _spec(size)
    return _cylinder_cutter(
        spec.insert_hole_diameter / 2, spec.insert_depth if depth is None else depth
    )


def hex_nut_pocket(size: str = "M3", clearance: float = 0.2, depth: float | None = None) -> Part:
    """Create a hexagonal nut-trap cutter.

    The hexagon's corners lie on the X axis and two flats are parallel to X.

    Args:
        size: Fastener designation (e.g. ``"M3"``).
        clearance: Extra width added across the flats.
        depth: Pocket depth along -Z. Defaults to the nut thickness plus ``clearance``.

    Returns:
        A hexagonal prism solid spanning Z = -depth .. 0.
    """
    spec = _spec(size)
    across_flats = spec.nut_across_flats + clearance
    circumradius = across_flats / math.sqrt(3)
    pocket_depth = spec.nut_thickness + clearance if depth is None else depth
    with BuildPart() as pocket:
        with BuildSketch():
            RegularPolygon(radius=circumradius, side_count=6)
        extrude(amount=-pocket_depth)
    return pocket.part


__all__ = [
    "FASTENERS",
    "FastenerSpec",
    "clearance_hole",
    "heat_set_insert_hole",
    "hex_nut_pocket",
]
