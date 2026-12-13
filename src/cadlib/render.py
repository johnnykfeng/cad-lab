"""Headless multi-view preview renderer (2x2 contact sheet)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from build123d import Compound, Part, export_stl


class RenderError(RuntimeError):
    """Raised when a preview cannot be rendered (missing deps or no GL context)."""


# (title, camera direction from the part center, view-up) laid out row-major in the 2x2 sheet.
# Z is up; Front looks along +Y from -Y, Right looks along -X from +X.
_VIEWS: tuple[tuple[str, tuple[float, float, float], tuple[float, float, float]], ...] = (
    ("Isometric", (1.0, -1.0, 0.9), (0.0, 0.0, 1.0)),
    ("Front", (0.0, -1.0, 0.0), (0.0, 0.0, 1.0)),
    ("Top", (0.0, 0.0, 1.0), (0.0, 1.0, 0.0)),
    ("Right", (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
)


def render_overview(
    part: Part | Compound,
    out_path: str | Path,
    window_size: tuple[int, int] = (1600, 1200),
    mesh_tolerance: float = 0.05,
    mesh_angular_tolerance: float = 0.2,
) -> Path:
    """Render a 2x2 contact sheet (isometric, front, top, right) to a PNG.

    Uses PyVista off-screen rendering on a temporary STL export. Requires the
    ``render`` extra (``uv sync --extra render``).

    Args:
        part: The build123d shape to render.
        out_path: Destination PNG path (parent directories are created).
        window_size: Output image size in pixels (width, height).
        mesh_tolerance: STL linear tessellation tolerance in millimeters.
        mesh_angular_tolerance: STL angular tessellation tolerance in radians.

    Returns:
        The path of the written image.

    Raises:
        RenderError: If PyVista is unavailable or off-screen rendering fails.
    """
    try:
        import pyvista as pv
    except ImportError as exc:  # pragma: no cover - depends on install
        raise RenderError("pyvista is not installed; run `uv sync --all-extras`") from exc

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
        try:  # headless CI: fall back to a virtual framebuffer if available
            pv.start_xvfb()
        except Exception:  # pragma: no cover - environment specific
            pass

    pv.OFF_SCREEN = True
    with tempfile.TemporaryDirectory() as tmp:
        stl_path = Path(tmp) / "preview.stl"
        export_stl(
            part, str(stl_path), tolerance=mesh_tolerance, angular_tolerance=mesh_angular_tolerance
        )
        mesh = pv.read(str(stl_path))

    try:
        plotter = pv.Plotter(shape=(2, 2), off_screen=True, window_size=list(window_size))
        center = mesh.center
        for index, (title, direction, view_up) in enumerate(_VIEWS):
            plotter.subplot(index // 2, index % 2)
            plotter.set_background("white")
            plotter.add_mesh(mesh, color="#8fb4d9", smooth_shading=False, show_edges=False)
            plotter.add_mesh(
                mesh.extract_feature_edges(feature_angle=30),
                color="#1f2933",
                line_width=1.5,
            )
            plotter.add_text(title, position="upper_left", font_size=10, color="black")
            plotter.camera_position = [
                tuple(c + d for c, d in zip(center, direction, strict=True)),
                tuple(center),
                view_up,
            ]
            plotter.enable_parallel_projection()
            plotter.reset_camera()
        plotter.screenshot(str(out))
        plotter.close()
    except Exception as exc:  # pragma: no cover - depends on GL environment
        raise RenderError(f"Off-screen rendering failed: {exc}") from exc

    return out
