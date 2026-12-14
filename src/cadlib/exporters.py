"""Export helpers for writing CAD artifacts into the gitignored ``exports/`` tree."""

from __future__ import annotations

from pathlib import Path

from build123d import Compound, Mesher, Part, export_step

from cadlib.drawing import export_technical_drawing


def export_model(part: Part | Compound, out_dir: str | Path, name: str) -> dict[str, Path]:
    """Write STEP, 3MF, and SVG technical drawing files for a part.

    Args:
        part: The build123d shape to export.
        out_dir: Destination directory (conventionally ``exports/<category>/<model_name>``).
            It is created if it does not exist.
        name: File stem used for the exported files.

    Returns:
        Mapping of format (``"step"``, ``"3mf"``, ``"svg"``) to the written file path.
    """
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    step_path = out_path / f"{name}.step"
    export_step(part, str(step_path))

    mf_path = out_path / f"{name}.3mf"
    mesher = Mesher()
    mesher.add_shape(part)
    mesher.write(str(mf_path))

    svg_path = export_technical_drawing(part, out_path / f"{name}.svg", title=name)

    return {"step": step_path, "3mf": mf_path, "svg": svg_path}
