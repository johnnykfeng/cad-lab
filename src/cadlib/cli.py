"""``cad`` command-line interface: scaffold, build, verify, and catalog models."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from enum import StrEnum
from pathlib import Path

import typer
from pydantic import ValidationError
from rich.console import Console

from cadlib.exporters import export_model
from cadlib.loader import load_model_module
from cadlib.render import RenderError, render_overview
from cadlib.schema import ModelSpec, load_spec
from cadlib.validators import assert_valid_solid

app = typer.Typer(help="AI-assisted CAD workflow for build123d models.", no_args_is_help=True)
console = Console()

CATALOG_START = "<!-- CATALOG:START -->"
CATALOG_END = "<!-- CATALOG:END -->"
DEFAULT_MATERIALS = {"fdm": "PETG", "resin": "Standard resin", "cnc": "6061-T6 aluminum"}


class Process(StrEnum):
    """Supported manufacturing processes."""

    fdm = "fdm"
    resin = "resin"
    cnc = "cnc"


def find_repo_root(start: Path | None = None) -> Path:
    """Locate the repository root (the directory holding ``templates/part_template``).

    Args:
        start: Directory to start searching from. Defaults to the current directory.

    Returns:
        The repository root. Falls back to the package's source checkout.
    """
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "pyproject.toml").is_file() and (
            candidate / "templates" / "part_template"
        ).is_dir():
            return candidate
    return Path(__file__).resolve().parents[2]


def scaffold_model(root: Path, category: str, name: str, process: str) -> Path:
    """Copy the part template into ``models/<category>/<name>/`` and fill in placeholders.

    Args:
        root: Repository root.
        category: Model category (folder under ``models/``).
        name: Model name (folder under the category).
        process: Manufacturing process (``fdm``, ``resin``, or ``cnc``).

    Returns:
        The path of the new model directory.

    Raises:
        FileExistsError: If the target directory already exists.
    """
    target = root / "models" / category / name
    if target.exists():
        raise FileExistsError(f"{target} already exists")
    shutil.copytree(
        root / "templates" / "part_template",
        target,
        ignore=shutil.ignore_patterns("__pycache__", "previews", "*.pyc"),
    )
    replacements = {
        "{{name}}": name,
        "{{category}}": category,
        "{{process}}": process,
        "{{material}}": DEFAULT_MATERIALS[process],
    }
    for filename in ("spec.yaml", "README.md"):
        path = target / filename
        text = path.read_text(encoding="utf-8")
        for token, value in replacements.items():
            text = text.replace(token, value)
        path.write_text(text, encoding="utf-8")
    return target


def build_catalog_table(root: Path) -> str:
    """Render a Markdown table of every model found under ``models/``.

    Args:
        root: Repository root.

    Returns:
        Markdown table text (header plus one row per model).
    """
    rows = [
        "| Model | Category | Process | Material | Status | Preview |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for spec_path in sorted((root / "models").glob("**/spec.yaml")):
        model_dir = spec_path.parent
        rel_dir = model_dir.relative_to(root).as_posix()
        try:
            spec = load_spec(model_dir)
        except (ValidationError, FileNotFoundError) as exc:
            console.print(f"[yellow]Skipping {rel_dir}: {exc}[/yellow]")
            continue
        preview = model_dir / "previews" / "overview.png"
        preview_cell = (
            f'<img src="{preview.relative_to(root).as_posix()}" width="160">'
            if preview.is_file()
            else "-"
        )
        rows.append(
            f"| [{spec.name}]({rel_dir}/) | {spec.category} | {spec.process} | "
            f"{spec.material} | {spec.status} | {preview_cell} |"
        )
    return "\n".join(rows)


def update_readme_catalog(root: Path) -> bool:
    """Rewrite the catalog block in the root ``README.md``.

    Args:
        root: Repository root.

    Returns:
        True if the README content changed.

    Raises:
        ValueError: If the catalog markers are missing from the README.
    """
    readme = root / "README.md"
    text = readme.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(CATALOG_START) + r".*?" + re.escape(CATALOG_END), re.DOTALL)
    if not pattern.search(text):
        raise ValueError(f"{CATALOG_START} / {CATALOG_END} markers not found in {readme}")
    block = f"{CATALOG_START}\n{build_catalog_table(root)}\n{CATALOG_END}"
    new_text = pattern.sub(lambda _m: block, text)
    if new_text != text:
        readme.write_text(new_text, encoding="utf-8")
    return new_text != text


def _load_spec_or_exit(model_dir: Path) -> ModelSpec:
    """Load ``spec.yaml`` or exit the CLI with a readable error.

    Args:
        model_dir: Model directory.

    Returns:
        The validated spec.
    """
    try:
        return load_spec(model_dir)
    except (ValidationError, FileNotFoundError) as exc:
        console.print(f"[red]Invalid spec for {model_dir}:[/red]\n{exc}")
        raise typer.Exit(1) from exc


def _build_and_export(root: Path, model_dir: Path, spec: ModelSpec):
    """Build a model, validate it, and export STEP, 3MF, and SVG technical drawing.

    Args:
        root: Repository root (exports go to ``root/exports``).
        model_dir: Model directory.
        spec: The model's validated spec.

    Returns:
        The built shape.
    """
    module = load_model_module(model_dir)
    part = module.build()
    try:
        assert_valid_solid(part, expected_solids=len(part.solids()) or 1)
    except AssertionError as exc:
        console.print(f"[red]Build produced invalid geometry:[/red] {exc}")
        raise typer.Exit(1) from exc
    out_dir = root / "exports" / spec.category / model_dir.name
    written = export_model(part, out_dir, model_dir.name)
    for fmt, path in written.items():
        console.print(f"[green]Exported {fmt}:[/green] {path}")
    return part


@app.command()
def new(
    target: str = typer.Argument(..., help="<category>/<name>, e.g. brackets/motor_mount"),
    process: Process = typer.Option(Process.fdm, "--process", help="Manufacturing process."),
) -> None:
    """Scaffold a new model from templates/part_template."""
    parts = target.strip("/").split("/")
    if len(parts) != 2 or not all(parts):
        console.print("[red]Target must look like <category>/<name>[/red]")
        raise typer.Exit(1)
    category, name = parts
    try:
        path = scaffold_model(find_repo_root(), category, name, process.value)
    except FileExistsError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1) from exc
    console.print(f"[green]Created[/green] {path}")


@app.command()
def build(model_dir: Path = typer.Argument(..., help="Path to models/<category>/<name>")) -> None:
    """Build a model, validate it, and export STEP, 3MF, and SVG technical drawing to exports/."""
    root = find_repo_root()
    model_dir = model_dir.resolve()
    spec = _load_spec_or_exit(model_dir)
    _build_and_export(root, model_dir, spec)


@app.command()
def verify(
    model_dir: Path = typer.Argument(..., help="Path to models/<category>/<name>"),
    render: bool = typer.Option(
        True, "--render/--no-render", help="Generate previews/overview.png"
    ),
) -> None:
    """Validate spec, run tests, build/export, and render previews/overview.png."""
    root = find_repo_root()
    model_dir = model_dir.resolve()
    spec = _load_spec_or_exit(model_dir)
    console.print(f"[green]spec.yaml OK[/green] ({spec.name}, {spec.process})")

    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(model_dir / "test_model.py")], cwd=root, check=False
    )
    if result.returncode != 0:
        console.print("[red]Tests failed[/red]")
        raise typer.Exit(result.returncode)

    part = _build_and_export(root, model_dir, spec)

    if render:
        try:
            out = render_overview(part, model_dir / "previews" / "overview.png")
        except RenderError as exc:
            console.print(f"[red]Preview rendering failed:[/red] {exc}")
            raise typer.Exit(1) from exc
        console.print(f"[green]Preview:[/green] {out}")


@app.command()
def catalog() -> None:
    """Update the model catalog table in the root README.md."""
    root = find_repo_root()
    try:
        changed = update_readme_catalog(root)
    except (ValueError, FileNotFoundError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1) from exc
    console.print("[green]README catalog updated[/green]" if changed else "Catalog up to date")


if __name__ == "__main__":
    app()
