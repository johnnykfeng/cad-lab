# AGENTS.md — AI-Assisted CAD Repository (`build123d`)

This repository is a parametric CAD monorepo built with Python and `build123d`. Follow these rules strictly when creating or modifying models and library code.

## 1. Core Commands

Always run commands via `uv`:

* **Scaffold a new model:** `uv run cad new <category>/<model_name> --process <fdm|resin|cnc>`
* **Build, validate, & render a model:** `uv run cad verify models/<category>/<model_name>`
* **Export STEP, 3MF, & SVG technical drawing locally:** `uv run cad build models/<category>/<model_name>`
* **Update README model catalog:** `uv run cad catalog`
* **Run tests:** `uv run pytest`
* **Lint & format:** `uv run ruff check . && uv run ruff format --check .`

## 2. Mandatory Guideline Routing

Before writing any CAD geometry, **read the relevant guidelines in `docs/guidelines/`**:

1. **Always read:** `docs/guidelines/build123d_guidelines.md`
2. **Read ONLY the manufacturing guideline matching `spec.yaml`'s `process` field:**
   * `fdm` → `docs/guidelines/3d_printing_guidelines.md`
   * `resin` → `docs/guidelines/resin_printing_guidelines.md`
   * `cnc` → `docs/guidelines/cnc_machining_guidelines.md`

3. **Look up build123d API details for the pinned version only:** Find the `build123d` version locked in `uv.lock` and check syntax, signatures, defaults, and breaking changes against the official docs for that exact version: `https://build123d.readthedocs.io/en/v<version>/` (for example, `v0.14.0`). When using Context7, pass the same version. Do not use `/en/latest/` or memory for API details, because they can differ from the installed SDK.

Do not mix manufacturing rules across processes unless `spec.yaml` explicitly specifies a hybrid part.

## 3. Standard Model Workflow

Every model lives in `models/<category>/<model_name>/` and must follow this loop:

1. **Define `spec.yaml`**: Set `name`, `category`, `process`, `material`, `status`, and target `bounding_box_mm`.
2. **Implement `model.py`**:
   * Define a `@dataclass` named `Params` with all dimensions in **millimeters (mm)**.
   * Implement `def build(params: Params = Params()) -> Part | Compound:`.
   * Reuse proven hardware primitives from `src/cadlib/hardware/` instead of reinventing fastener bosses or nut traps.
3. **Write `test_model.py`**:
   * Assert the part is valid via `cadlib.validators.assert_valid_solid` (note: `is_valid` is a property, not a method, in build123d >= 0.10).
   * Assert expected solid count (e.g., `len(part.solids()) == 1`).
   * Assert bounding box dimensions match `spec.yaml` within tolerance.
4. **Verify & Visually Inspect**:
   * Run `uv run cad verify models/<category>/<model_name>` (exports `.step`, `.3mf`, and a 4-view orthographic + isometric `.svg` technical drawing with outer dimensions to `exports/<category>/<model_name>/`).
   * Open and visually inspect `previews/overview.png` to check for inverted cuts, floating geometry, or misaligned holes.
   * Iterate until all tests pass and the preview looks correct.

## 4. Hard Boundaries

* **Never commit generated CAD exports** (`.stl`, `.step`, `.3mf`, `.brep`, or exported `.svg` drawings). All exports belong in gitignored `exports/`.
* **Keep `build()` headless-safe**: Never call `ocp_vscode.show()` or GUI viewers inside `build()`. Guard interactive viewing behind `if __name__ == "__main__":`.
* **No CadQuery syntax**: Never use `.workplane()`, `.cboreHole()`, `.transformed()`, or `.val()`.
* **No hardcoded magic numbers**: All functional dimensions and clearances must live in `Params`.
* **Update the catalog**: Run `uv run cad catalog` after adding a new model or changing its status/preview.