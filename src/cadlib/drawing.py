"""Technical drawing (SVG) generator using build123d's native drafting primitives."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from build123d import (
    Compound,
    Drafting,
    ExportSVG,
    ExtensionLine,
    LineType,
    Location,
    PageSize,
    Part,
    Shape,
    TechnicalDrawing,
    Text,
    Unit,
    Vector,
)

# Standard engineering drawing scales (largest to smallest).
_STANDARD_SCALES: tuple[float, ...] = (
    5.0,
    2.0,
    1.0,
    0.5,
    0.25,
    0.2,
    0.1,
    0.05,
    0.02,
    0.01,
)

# Usable drawing region inside an A4 landscape TechnicalDrawing border (mm).
_DRAW_X_MIN = -126.0
_DRAW_X_MAX = 128.0
_DRAW_Y_MIN = -82.0
_DRAW_Y_MAX = 82.0
_TITLE_BLOCK_Y_MAX = -42.0


def _format_dimension(value_mm: float) -> str:
    """Format a millimeter dimension cleanly without trailing zeros.

    Args:
        value_mm: Dimension value in millimeters.

    Returns:
        Formatted string (e.g. ``"50"`` or ``"12.5"``).
    """
    rounded = round(value_mm, 2)
    if abs(rounded - round(rounded)) < 1e-6:
        return str(int(round(rounded)))
    return f"{rounded:.2f}".rstrip("0").rstrip(".")


def _choose_scale(
    dx: float,
    dy: float,
    dz: float,
    iso_w: float,
    iso_h: float,
) -> float:
    """Pick a standard engineering scale so all four views fit cleanly on A4.

    Args:
        dx: Part extent along X (mm).
        dy: Part extent along Y (mm).
        dz: Part extent along Z (mm).
        iso_w: Unscaled isometric projection width (mm).
        iso_h: Unscaled isometric projection height (mm).

    Returns:
        Scale factor (sheet mm per model mm).
    """
    # Reserve space for dimension lines, labels, and inter-view gaps.
    margin_x = 60.0
    margin_y = 48.0
    usable_w = (_DRAW_X_MAX - _DRAW_X_MIN) - margin_x
    usable_h = (_DRAW_Y_MAX - _DRAW_Y_MIN) - margin_y

    # Left column holds Front (dx x dz) and Top (dx x dy).
    # Right side holds Right (dy x dz) beside Front and Isometric (iso_w x iso_h) above title block.
    needed_w = max(dx + dy, dx + iso_w, 1e-3)
    needed_h = max(dz + dy, iso_h + 45.0, 1e-3)

    max_scale = min(usable_w / needed_w, usable_h / needed_h)
    for scale in _STANDARD_SCALES:
        if scale <= max_scale:
            return scale
    return max(max_scale, 1e-4)


def _project_and_center(
    part: Part | Compound,
    viewpoint: tuple[float, float, float],
    up: tuple[float, float, float],
    look_at: Vector,
    scale: float,
) -> tuple[Compound, Compound, float, float]:
    """Project a shape to 2D, scale it, and center it at the origin.

    Args:
        part: The 3D shape to project.
        viewpoint: Camera position in model coordinates.
        up: Camera up direction vector.
        look_at: Target point in model coordinates.
        scale: Sheet scale factor.

    Returns:
        Tuple of ``(visible_compound, hidden_compound, width, height)`` in sheet mm.
    """
    visible_edges, hidden_edges = part.drawing_view(
        viewpoint=viewpoint,
        up=up,
        look_at=look_at,
    )
    vis = Compound(visible_edges) if visible_edges else Compound()
    hid = Compound(hidden_edges) if hidden_edges else Compound()

    if scale != 1.0:
        if visible_edges:
            vis = vis.scale(scale)
        if hidden_edges:
            hid = hid.scale(scale)

    ref = vis if visible_edges else hid
    bb = ref.bounding_box()
    offset = Vector(-bb.center().X, -bb.center().Y, 0.0)
    if visible_edges:
        vis = vis.moved(Location(offset))
    if hidden_edges:
        hid = hid.moved(Location(offset))

    return vis, hid, bb.size.X, bb.size.Y


def _place(shape: Compound, x: float, y: float) -> Compound:
    """Translate a 2D compound to ``(x, y, 0)``.

    Args:
        shape: The 2D compound to move.
        x: Target X coordinate in sheet mm.
        y: Target Y coordinate in sheet mm.

    Returns:
        Translated compound.
    """
    if not shape.edges():
        return shape
    return shape.moved(Location((x, y, 0.0)))


def _add_if_nonempty(exporter: ExportSVG, shape: Shape, layer: str) -> None:
    """Add a shape to an SVG exporter layer only if it contains geometry.

    Args:
        exporter: Target :class:`ExportSVG` instance.
        shape: Shape or compound to add.
        layer: Layer name registered on the exporter.
    """
    if shape.edges() or shape.faces():
        exporter.add_shape(shape, layer=layer)


def export_technical_drawing(
    part: Part | Compound,
    out_path: str | Path,
    title: str = "Part",
    drawing_number: str = "B3D-1",
    designed_by: str = "build123d",
) -> Path:
    """Generate a 4-view orthographic + isometric SVG technical drawing with outer dimensions.

    Follows third-angle projection layout: Top above Front, Right beside Front,
    and Isometric in the upper-right quadrant, enclosed in an A4 landscape
    ``TechnicalDrawing`` border and title block.

    Args:
        part: The build123d shape to document.
        out_path: Destination ``.svg`` file path.
        title: Part title shown in the title block.
        drawing_number: Drawing identifier shown in the title block.
        designed_by: Author/tool name shown in the title block.

    Returns:
        The written SVG :class:`Path`.
    """
    svg_path = Path(out_path)
    svg_path.parent.mkdir(parents=True, exist_ok=True)

    bb = part.bounding_box()
    dx, dy, dz = bb.size.X, bb.size.Y, bb.size.Z
    center = bb.center()
    dist = max(dx, dy, dz, 10.0) * 10.0

    # Measure unscaled isometric extents to choose a clean engineering scale.
    _, _, iso_w_raw, iso_h_raw = _project_and_center(
        part,
        viewpoint=(center.X + dist, center.Y - dist, center.Z + dist),
        up=(0, 0, 1),
        look_at=center,
        scale=1.0,
    )
    scale = _choose_scale(dx, dy, dz, iso_w_raw, iso_h_raw)

    # Project all four views at the chosen scale.
    front_vis, front_hid, fw, fh = _project_and_center(
        part,
        viewpoint=(center.X, center.Y - dist, center.Z),
        up=(0, 0, 1),
        look_at=center,
        scale=scale,
    )
    top_vis, top_hid, tw, th = _project_and_center(
        part,
        viewpoint=(center.X, center.Y, center.Z + dist),
        up=(0, 1, 0),
        look_at=center,
        scale=scale,
    )
    right_vis, right_hid, rw, rh = _project_and_center(
        part,
        viewpoint=(center.X + dist, center.Y, center.Z),
        up=(0, 0, 1),
        look_at=center,
        scale=scale,
    )
    iso_vis, iso_hid, iw, ih = _project_and_center(
        part,
        viewpoint=(center.X + dist, center.Y - dist, center.Z + dist),
        up=(0, 0, 1),
        look_at=center,
        scale=scale,
    )

    # Compute clean third-angle view centers inside the A4 frame.
    h_gap = 26.0
    v_gap = 24.0
    left_margin = 22.0  # room for height dimension on the left of Front
    bottom_margin = 24.0  # room for width dimension below Front

    front_x = _DRAW_X_MIN + left_margin + fw / 2.0
    front_y = max(_TITLE_BLOCK_Y_MAX + 12.0, _DRAW_Y_MIN + bottom_margin) + fh / 2.0
    # Keep Top view below the upper border; shift Front down slightly if needed.
    top_y = front_y + fh / 2.0 + v_gap + th / 2.0
    if top_y + th / 2.0 + 10.0 > _DRAW_Y_MAX:
        shift = (top_y + th / 2.0 + 10.0) - _DRAW_Y_MAX
        front_y -= shift
        top_y -= shift

    top_x = front_x
    right_x = front_x + fw / 2.0 + h_gap + rw / 2.0
    right_y = front_y

    iso_x = _DRAW_X_MAX - iw / 2.0 - 8.0
    iso_y = _DRAW_Y_MAX - ih / 2.0 - 8.0

    # Build title block and border.
    border = TechnicalDrawing(
        designed_by=designed_by,
        design_date=date.today(),
        page_size=PageSize.A4,
        title=title,
        sub_title="Units: mm",
        drawing_number=drawing_number,
        sheet_number=1,
        drawing_scale=scale,
    )

    # Outer bounding-box dimension annotations (width on Front, height on Front, depth on Top).
    draft = Drafting(
        font_size=3.5,
        arrow_length=2.5,
        line_width=0.35,
        pad_around_text=1.5,
        display_units=False,
        extension_gap=1.5,
    )
    dim_offset = 10.0

    width_dim = ExtensionLine(
        border=[
            (front_x - fw / 2.0, front_y - fh / 2.0, 0.0),
            (front_x + fw / 2.0, front_y - fh / 2.0, 0.0),
        ],
        offset=-dim_offset,
        draft=draft,
        label=_format_dimension(dx),
    )
    height_dim = ExtensionLine(
        border=[
            (front_x - fw / 2.0, front_y - fh / 2.0, 0.0),
            (front_x - fw / 2.0, front_y + fh / 2.0, 0.0),
        ],
        offset=dim_offset,
        draft=draft,
        label=_format_dimension(dz),
    )
    depth_dim = ExtensionLine(
        border=[
            (top_x + tw / 2.0, top_y - th / 2.0, 0.0),
            (top_x + tw / 2.0, top_y + th / 2.0, 0.0),
        ],
        offset=-dim_offset,
        draft=draft,
        label=_format_dimension(dy),
    )

    # View labels placed above each orthographic view.
    label_gap = 5.0
    front_label = Text("Front", font_size=4.5).moved(
        Location((front_x, front_y + fh / 2.0 + label_gap, 0.0))
    )
    top_label = Text("Top", font_size=4.5).moved(
        Location((top_x, top_y + th / 2.0 + label_gap, 0.0))
    )
    right_label = Text("Right", font_size=4.5).moved(
        Location((right_x, right_y + rh / 2.0 + label_gap, 0.0))
    )

    # Export to SVG with distinct layers for visible, hidden, and annotation geometry.
    exporter = ExportSVG(unit=Unit.MM, scale=1, margin=5)
    exporter.add_layer("visible", line_color="black", line_weight=0.35)
    exporter.add_layer(
        "hidden",
        line_color=0x8C8C8C,
        line_weight=0.2,
        line_type=LineType.ISO_DASH,
    )
    exporter.add_layer("annotations", line_color="black", line_weight=0.25)

    for vis, hid, vx, vy in (
        (front_vis, front_hid, front_x, front_y),
        (top_vis, top_hid, top_x, top_y),
        (right_vis, right_hid, right_x, right_y),
        (iso_vis, iso_hid, iso_x, iso_y),
    ):
        _add_if_nonempty(exporter, _place(vis, vx, vy), "visible")
        _add_if_nonempty(exporter, _place(hid, vx, vy), "hidden")

    for annotation in (
        border,
        width_dim,
        height_dim,
        depth_dim,
        front_label,
        top_label,
        right_label,
    ):
        exporter.add_shape(annotation, layer="annotations")

    exporter.write(str(svg_path))
    return svg_path
