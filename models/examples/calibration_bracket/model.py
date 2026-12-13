"""L-shaped calibration bracket with M3 mounting holes (FDM)."""

from dataclasses import dataclass

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    Compound,
    Mode,
    Part,
    Pos,
    Rot,
    chamfer,
    fillet,
    insert,
)

from cadlib.hardware.fasteners import clearance_hole


@dataclass
class Params:
    """All dimensions in millimeters."""

    width: float = 40.0  # X extent
    base_depth: float = 30.0  # Y extent of the base plate
    wall_height: float = 30.0  # Z extent of the vertical wall
    thickness: float = 4.0  # base and wall thickness
    screw_size: str = "M3"
    hole_clearance: float = 0.3  # added to nominal screw diameter
    hole_spacing: float = 24.0  # X spacing between hole pairs
    base_hole_inset: float = 8.0  # base hole distance from the free edge (Y)
    wall_hole_inset: float = 8.0  # wall hole distance from the top edge (Z)
    cut_overshoot: float = 0.5  # cutter extension past faces to avoid coplanar booleans
    corner_radius: float = 1.5  # vertical outer corner fillet
    internal_fillet: float = 2.0  # fillet where wall meets base
    bottom_chamfer: float = 0.6  # 45 degree chamfer on the build-plate edges
    edge_tolerance: float = 0.01  # selection tolerance for edge filtering


def build(params: Params = Params()) -> Part | Compound:
    """Build the L-bracket.

    The base plate rests on Z = 0 and the wall rises along +Z at Y = 0. Dress-up
    features (corner fillets, internal fillet, bottom chamfer) are applied last.

    Args:
        params: Dimensions for the bracket (millimeters).

    Returns:
        The finished bracket solid.
    """
    p = params
    with BuildPart() as bracket:
        # Base plate and vertical wall.
        Box(p.width, p.base_depth, p.thickness, align=(Align.CENTER, Align.MIN, Align.MIN))
        Box(p.width, p.thickness, p.wall_height, align=(Align.CENTER, Align.MIN, Align.MIN))

        # Vertical M3 clearance holes through the base.
        base_depth_cut = p.thickness + 2 * p.cut_overshoot
        base_cutter = clearance_hole(p.screw_size, p.hole_clearance, base_depth_cut)
        for x in (-p.hole_spacing / 2, p.hole_spacing / 2):
            insert(
                Pos(x, p.base_depth - p.base_hole_inset, p.thickness + p.cut_overshoot)
                * base_cutter,
                mode=Mode.SUBTRACT,
            )

        # Horizontal M3 clearance holes through the wall (cutter axis rotated onto +Y).
        wall_depth_cut = p.thickness + 2 * p.cut_overshoot
        wall_cutter = clearance_hole(p.screw_size, p.hole_clearance, wall_depth_cut)
        for x in (-p.hole_spacing / 2, p.hole_spacing / 2):
            insert(
                Pos(x, -p.cut_overshoot, p.wall_height - p.wall_hole_inset)
                * Rot(X=90)
                * wall_cutter,
                mode=Mode.SUBTRACT,
            )

        # Dress-up features last. Internal fillet first (full-length concave edge along X),
        # then the vertical outer corners; the reverse order fails in OCCT.
        tol = p.edge_tolerance
        inner_edges = (
            bracket.edges()
            .filter_by(Axis.X)
            .filter_by_position(Axis.Y, p.thickness - tol, p.thickness + tol)
            .filter_by_position(Axis.Z, p.thickness - tol, p.thickness + tol)
        )
        fillet(inner_edges, radius=min(p.internal_fillet, p.thickness * 0.5))
        # Only the outer corner lines at the X extremes (not hole seam edges).
        corner_edges = [
            e
            for e in bracket.edges().filter_by(Axis.Z)
            if abs(abs(e.center().X) - p.width / 2) < tol
        ]
        fillet(corner_edges, radius=p.corner_radius)

        # 45 degree chamfer on every edge touching the build plate (no bottom fillets);
        # this also relieves elephant's foot around the bottom of the base holes.
        bottom_edges = bracket.edges().group_by(Axis.Z)[0]
        chamfer(bottom_edges, length=p.bottom_chamfer)

    return bracket.part


if __name__ == "__main__":
    from ocp_vscode import show

    show(build())
