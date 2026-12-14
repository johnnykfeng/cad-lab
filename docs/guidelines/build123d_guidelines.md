# AI Coding & Design Guidelines for `build123d`

This document defines the coding standards, architectural patterns, and CAD best practices for generating parametric 3D models using the Python `build123d` library. Follow these rules strictly to avoid geometric kernel (OCCT) failures, syntax hallucinations, and unmaintainable code.

---

## 1. Core Paradigm & Imports

* **Use Builder Mode by Default:** Prefer `build123d`'s **Builder Mode** (`with BuildPart():`, `with BuildSketch():`, `with BuildLine():`) over Algebra Mode for complex parts. Builder Mode provides clearer hierarchy, explicit scoping, and easier debugging.
* **Do Not Hallucinate CadQuery Syntax:** `build123d` is *not* CadQuery. Never use `.workplane()`, `.cboreHole()`, `.transformed()`, or `.val()`.
* **Standard Imports:** Always import directly from `build123d`. Avoid wildcard imports in production modules if possible, though `from build123d import *` is acceptable for standalone part scripts.

```python
from build123d import (
    Align,
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Rectangle,
    Select,
    SortBy,
    chamfer,
    export_step,
    export_stl,
    extrude,
    fillet,
)
```

---

## 2. Parametric Architecture

Every generated part must be fully parametric and easy to modify.

1. **Top-Level Configuration:** Define all dimensions, tolerances, and feature counts as constants or a `@dataclass` at the top of the file. Use **millimeters (mm)** as the universal unit.
2. **Derived Dimensions:** Calculate dependent dimensions from base parameters rather than hardcoding magic numbers.
3. **Modular Functions:** Encapsulate the part creation in a dedicated `build_<part_name>()` function that returns a `Part` (or `Compound`) object.

```python
from dataclasses import dataclass
from build123d import *


@dataclass
class BracketConfig:
    width: float = 50.0
    depth: float = 30.0
    thickness: float = 5.0
    hole_diameter: float = 5.2
    fillet_radius: float = 2.0


def build_bracket(cfg: BracketConfig = BracketConfig()) -> Part:
    with BuildPart() as part:
        ...
    return part.part
```

---

## 3. Coordinate Systems, Alignment, & Positioning

Misaligned geometry is the most common source of AI-generated CAD errors.

* **Explicit Alignment:** Always specify the `align` parameter on 3D primitives (`Box`, `Cylinder`) and 2D primitives (`Rectangle`, `SlotOverall`) when precision matters.
  * Example: `Box(w, d, h, align=(Align.CENTER, Align.CENTER, Align.MIN))` places the bottom face squarely on $Z = 0$.
* **Use `Locations` and `GridLocations`:** Position features using context managers rather than manually moving objects after creation.
  * `with Locations((x1, y1), (x2, y2)):`
  * `with GridLocations(x_spacing, y_spacing, x_count, y_count):`
  * `with PolarLocations(radius, count):`
* **Build on Existing Faces:** When adding features to an existing solid, reference the face directly rather than calculating offset planes manually:
  ```python
  top_face = part.faces().sort_by(Axis.Z)[-1]
  with BuildSketch(top_face):
      Circle(radius=5)
  extrude(amount=-10, mode=Mode.SUBTRACT)
  ```

---

## 4. Boolean Operations & Modes

* **Explicit Modes:** Always be explicit when subtracting or intersecting:
  * `mode=Mode.ADD` (default)
  * `mode=Mode.SUBTRACT` (for cuts, holes, pockets)
  * `mode=Mode.INTERSECT` (for common volumes)
  * `mode=Mode.PRIVATE` (for construction geometry that should not be added to the final part)
* **Avoid Coplanar Boolean Failures:** When cutting through a part (`Mode.SUBTRACT`), extend the cutting geometry slightly past the boundaries (e.g., `amount=-thickness` or `both=True` / `until=Until.NEXT`) rather than stopping *exactly* on a coplanar face if it causes kernel artifacts.

---

## 5. Topological Selection Rules

Never select faces, edges, or vertices by hardcoded list indices (e.g., `part.edges()[4]`) unless sorted deterministically.

* **Sorting:** Use `.sort_by(Axis.X | Axis.Y | Axis.Z)` or `.sort_by(SortBy.LENGTH | SortBy.AREA | SortBy.RADIUS)`.
* **Filtering:** Use `.filter_by(Axis.Z)` (for parallel edges/normal faces) or `.filter_by(GeomType.CIRCLE | GeomType.PLANE)`.
* **Grouping:** Use `.group_by(Axis.Z)[-1]` to get all edges/faces at the maximum Z height.
* **Last Operation:** Use `part.edges(Select.LAST)` or `part.faces(Select.NEW)` to target geometry created by the immediately preceding operation.

---

## 6. Fillets, Chamfers, and Shelling (Order of Operations)

The OpenCASCADE (OCCT) kernel is sensitive to feature order.

1. **Dress-Up Features Last:** Always apply `fillet()` and `chamfer()` at the **end** of the build sequence, after all major additive and subtractive features are complete.
2. **Safe Radii:** Ensure fillet/chamfer radii are strictly smaller than the adjacent wall thickness or edge length. Parameterize them safely (e.g., `min(cfg.fillet_radius, cfg.thickness * 0.4)`).
3. **Shelling (`offset`):** If hollowing out a solid using `offset(amount=-wall_thickness, openings=...)`, perform it *before* adding internal bosses, ribs, or mounting holes.

---

## 7. Exporting & Validation

Every standalone script must include a `__main__` block that validates the geometry and exports standard formats.

* **Validation:** Check `part.is_valid` (a property in `build123d >= 0.10`) before exporting.
* **Export Formats:** The `cad build` / `cad verify` pipeline automatically exports `.step` (for CAD interoperability), `.3mf` (for 3D printing), and a 4-view `.svg` technical drawing (Front, Top, Right, Isometric with outer bounding-box dimensions) into `exports/`.

```python
if __name__ == "__main__":
    model = build_bracket()
    assert model.is_valid, "Generated geometry is invalid!"
    export_step(model, "bracket.step")
    export_stl(model, "bracket.stl", tolerance=0.01, angular_tolerance=0.1)
```