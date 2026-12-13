# 3D Printing (DfAM) Design Guidelines for AI-Generated CAD

This document provides Design for Additive Manufacturing (DfAM) rules for generating 3D-printable parts in `build123d`. Unless explicitly instructed otherwise, assume the target manufacturing process is **FDM (Fused Deposition Modeling)** using a standard **0.4 mm nozzle** and **0.2 mm layer height**.

---

## 1. Print Orientation & Anisotropy

3D printed parts are **anisotropic**: they are strong along the XY plane (layer lines) and weakest along the Z axis (between layers).

* **Flat Base on $Z = 0$:** Orient the part so its largest flat surface rests on the $Z = 0$ plane (`Align.MIN` on Z) to maximize bed adhesion and eliminate unnecessary supports.
* **Load Direction:** Orient features that experience tensile or bending loads so the forces act parallel to the XY plane, not pulling layers apart along Z.
* **Avoid Tall, Thin Vertical Posts:** Small vertical pins snap easily along layer lines. If a pin is required, add a generous fillet at the base, make it a separate horizontal part, or use a metal dowel/screw instead.

---

## 2. Overhangs & Bridges

Design parts to be **support-free** whenever possible.

* **The 45-Degree Rule:** Avoid overhangs steeper than $45^\circ$ from the vertical axis. Use chamfers or angled gussets to support protruding features.
* **Bottom Edges (Chamfer, Don't Fillet):** Never put a rounded `fillet` on the bottom edge touching the build plate ($Z = 0$). The bottom of a fillet starts at a near-horizontal overhang, causing ugly drooping. Use a **$45^\circ$ `chamfer`** on bottom edges instead.
* **Bridging:** Unsupported horizontal spans (bridges) between two vertical supports should generally not exceed **15–20 mm**.
* **Counterbored Holes Facing Down:** If a counterbored hole must face the build plate, add a **sacrificial 1-layer bridge** (0.2 mm thick) across the smaller hole diameter, or use a sequential stepped bridge, so the upper hole doesn't print in mid-air.

---

## 3. Wall Thickness & Minimum Feature Sizes

Dimensions should align with standard FDM nozzle physics (0.4 mm nozzle $\approx$ 0.42–0.45 mm line width).

* **Minimum Wall Thickness:**
  * Non-structural / enclosures: **1.6 mm** (4 perimeters)
  * Structural / load-bearing: **2.4 mm – 3.2 mm**
  * Absolute minimum (thin fins/ribs): **0.8 mm – 1.0 mm**
* **Minimum Floor / Roof Thickness:** At least **1.2 mm** (6 layers at 0.2 mm layer height) to prevent pillowing or gaps over infill.
* **Embossed / Debossed Text:**
  * Minimum stroke width: **0.8 mm**
  * Depth / Height: **0.4 mm – 0.6 mm**
  * Prefer debossed (recessed) text on bottom or side faces, and embossed or debossed on top faces.

---

## 4. Tolerances & Clearances

FDM printers exhibit slight horizontal expansion, causing holes to print slightly smaller and outer dimensions slightly larger. Always build clearance into mating parts.

| Fit Type | Clearance (per side / radial) | Total Gap (diametral / width) | Use Case |
| :--- | :--- | :--- | :--- |
| **Tight / Press Fit** | `0.10 mm` | `0.20 mm` | Bearings, magnets, permanent pins |
| **Snug / Sliding Fit** | `0.20 mm` | `0.40 mm` | Snap-fit lids, sliding rails, removable pins |
| **Loose / Free Fit** | `0.30 mm – 0.40 mm` | `0.60 mm – 0.80 mm` | Hinges, print-in-place mechanisms, gears |

* **Parametric Clearance:** Always expose a `clearance` parameter (default `0.2` mm) in the part's configuration dataclass so the user can tune it for their specific printer.

---

## 5. Holes, Fasteners, & Hardware

* **Vertical Circular Holes:** Add `+0.2 mm` to `+0.3 mm` to the nominal diameter for clearance holes (e.g., an M3 screw needs a `3.2 mm – 3.4 mm` hole).
* **Horizontal Circular Holes:** Horizontal holes droop at the top. For holes $> 4\text{ mm}$ in diameter printed horizontally, either:
  * Use a **teardrop profile** (a $45^\circ$ pointed peak at the top of the circle).
  * Use a **diamond / hexagonal profile** for non-rotating shafts or nut traps.
* **Heat-Set Inserts:** When designing for brass heat-set inserts (e.g., M3), size the hole to the manufacturer's spec (typically `4.0 mm – 4.2 mm` for M3) and ensure at least **2.0 mm** of solid wall around the insert boss.
* **Captive Nuts:** Add `0.2 mm` clearance across the flats of hexagonal nut pockets.

---

## 6. Stress Relief & Corner Geometry

* **Internal Corners:** Always add a `fillet` (at least `1.0 mm – 2.0 mm`) to sharp internal corners. Sharp $90^\circ$ internal corners act as stress concentrators and cause cracks.
* **Vertical Outer Corners:** Add a small `fillet` (`1.0 mm – 2.0 mm`) to vertical outer corners. This reduces printer ringing/ghosting, improves print speed, and makes the part more ergonomic.
* **Elephant's Foot Compensation:** Adding a small `0.4 mm` to `0.6 mm` $45^\circ$ chamfer around the perimeter of the $Z = 0$ base prevents first-layer squish ("elephant's foot") from interfering with mating parts.