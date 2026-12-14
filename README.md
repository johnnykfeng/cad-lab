# cad-lab

AI-assisted parametric CAD monorepo built with Python and [`build123d`](https://github.com/gumyr/build123d).
Every model is a small, tested, parametric Python package with a `spec.yaml`, a `model.py`, tests,
and a rendered preview.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11 or 3.12.

```bash
uv sync --all-extras
```

## CLI

| Command | Purpose |
| :--- | :--- |
| `uv run cad new <category>/<name> --process <fdm\|resin\|cnc>` | Scaffold a model from `templates/part_template/` |
| `uv run cad build models/<category>/<name>` | Build, validate, and export STEP, 3MF, and SVG technical drawing to `exports/` |
| `uv run cad verify models/<category>/<name>` | Validate spec, run tests, build, and render `previews/overview.png` |
| `uv run cad catalog` | Refresh the model catalog below |

Other commands:

```bash
uv run pytest
uv run ruff check . && uv run ruff format --check .
```

## Repository layout

```text
AGENTS.md              Rules for AI agents working in this repo
docs/guidelines/       build123d + manufacturing (FDM / resin / CNC) design guidelines
src/cadlib/            Shared library and the `cad` CLI
src/cadlib/hardware/   Reusable fastener / hardware primitives
templates/             Scaffold for new models
models/<cat>/<name>/   spec.yaml, model.py, test_model.py, README.md, previews/
tests/                 Tests for cadlib itself
exports/               Generated STEP/3MF/SVG technical drawing files (gitignored)
```

## Model catalog

<!-- CATALOG:START -->
| Model | Category | Process | Material | Status | Preview |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [calibration_bracket](models/examples/calibration_bracket/) | examples | fdm | PETG | wip | <img src="models/examples/calibration_bracket/previews/overview.png" width="160"> |
| [pullup_bar_pad](models/functional/pullup_bar_pad/) | functional | fdm | TPU | wip | <img src="models/functional/pullup_bar_pad/previews/overview.png" width="160"> |
<!-- CATALOG:END -->
