"""Tests for scaffolding and catalog helpers in cadlib.cli."""

import shutil
from pathlib import Path

import pytest

from cadlib.cli import find_repo_root, scaffold_model, update_readme_catalog
from cadlib.schema import load_spec

REPO_ROOT = find_repo_root(Path(__file__).parent)


@pytest.fixture()
def sandbox(tmp_path: Path) -> Path:
    """Create a throwaway repo root containing the template and a README.

    Args:
        tmp_path: pytest temporary directory.

    Returns:
        The sandbox root.
    """
    shutil.copytree(REPO_ROOT / "templates", tmp_path / "templates")
    (tmp_path / "README.md").write_text(
        "# T\n<!-- CATALOG:START -->\n<!-- CATALOG:END -->\n", encoding="utf-8"
    )
    return tmp_path


def test_scaffold_fills_spec(sandbox: Path) -> None:
    """`new` copies the template and fills in spec placeholders."""
    target = scaffold_model(sandbox, "demo", "widget", "cnc")
    spec = load_spec(target)
    assert (spec.name, spec.category, spec.process) == ("widget", "demo", "cnc")
    assert "{{" not in (target / "README.md").read_text(encoding="utf-8")


def test_scaffold_refuses_overwrite(sandbox: Path) -> None:
    """Scaffolding into an existing directory fails."""
    scaffold_model(sandbox, "demo", "widget", "fdm")
    with pytest.raises(FileExistsError):
        scaffold_model(sandbox, "demo", "widget", "fdm")


def test_catalog_lists_models(sandbox: Path) -> None:
    """The catalog block is rewritten with one row per model."""
    scaffold_model(sandbox, "demo", "widget", "fdm")
    assert update_readme_catalog(sandbox) is True
    text = (sandbox / "README.md").read_text(encoding="utf-8")
    assert "[widget](models/demo/widget/)" in text
    assert update_readme_catalog(sandbox) is False  # idempotent
