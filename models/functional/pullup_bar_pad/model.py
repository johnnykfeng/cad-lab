"""Parametric TPU door-frame padding spacer for a pull-up bar."""

from dataclasses import dataclass

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Compound,
    Locations,
    Mode,
    Part,
    Plane,
    Rectangle,
    chamfer,
    extrude,
    fillet,
)


@dataclass
class Params:
    """All dimensions in millimeters."""

    width: float = 50.0
    depth: float = 50.0
    bar_diameter: float = 36.0
    clearance: float = 0.2
    wall_thickness: float = 12.0
    jaw_extension: float = 12.0
    jaw_opening: float = 30.0
    jaw_tip_fillet: float = 6.0
    notch_depth: float = 25.0
    notch_width: float = 25.0
    notch_height: float = 25.0
    edge_chamfer: float = 1.0


def build(params: Params = Params()) -> Part | Compound:
    """Build the TPU pull-up bar door-frame padding spacer.

    The part rests flat on Z = 0 with the bar axis along Z so the C-clip jaws
    print support-free with maximum layer-line strength.

    Args:
        params: Dimensions for the part (millimeters).

    Returns:
        The finished solid. Must remain headless-safe (no viewer calls).
    """
    bar_cutout_r = (params.bar_diameter + params.clearance) / 2.0
    bar_center_x = params.depth + params.bar_diameter / 2.0
    total_length = bar_center_x + params.jaw_extension
    total_height_y = params.bar_diameter + 2.0 * params.wall_thickness

    with BuildPart() as part:
        # 1. Base 2D profile in XY plane, extruded vertically along Z (width).
        with BuildSketch(Plane.XY):
            Rectangle(
                total_length,
                total_height_y,
                align=(Align.MIN, Align.CENTER),
            )
            # Circular cutout for the pull-up bar.
            with Locations((bar_center_x, 0.0)):
                Circle(bar_cutout_r, mode=Mode.SUBTRACT)
            # Snap-on mouth opening through the right (+X) face.
            mouth_len = total_length - bar_center_x + 2.0
            with Locations((bar_center_x, 0.0)):
                Rectangle(
                    mouth_len,
                    params.jaw_opening,
                    align=(Align.MIN, Align.CENTER),
                    mode=Mode.SUBTRACT,
                )
        extrude(amount=params.width)

        # 2. Round the two outer vertical corners of the C-clip jaw tips (+X end).
        jaw_tip_edges = [
            e
            for e in part.edges().filter_by(Axis.Z).sort_by(Axis.X)[-4:]
            if abs(e.center().Y) > params.jaw_opening / 2.0 + 1.0
        ]
        if params.jaw_tip_fillet > 0 and jaw_tip_edges:
            fillet(jaw_tip_edges, radius=params.jaw_tip_fillet)

        # 3. Cut the corner clearance notch at the top-back-side corner
        #    (X = 0, Y = -total_height_y / 2, Z = width).
        if params.notch_depth > 0 and params.notch_width > 0 and params.notch_height > 0:
            with Locations((0.0, -total_height_y / 2.0, params.width)):
                Box(
                    params.notch_depth,
                    params.notch_width,
                    params.notch_height,
                    align=(Align.MIN, Align.MIN, Align.MAX),
                    mode=Mode.SUBTRACT,
                )

        # 4. Chamfer top and bottom perimeter edges (including elephant's foot
        #    compensation on Z = 0).
        if params.edge_chamfer > 0:
            top_bottom_edges = part.edges().group_by(Axis.Z)[0] + part.edges().group_by(Axis.Z)[-1]
            chamfer(top_bottom_edges, length=params.edge_chamfer)

    return part.part


if __name__ == "__main__":
    from ocp_vscode import show

    show(build())
