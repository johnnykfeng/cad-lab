# CNC Machining (DFM) Design Guidelines for AI-Generated CAD

This document provides Design for Manufacturability (DFM) rules for generating CNC-machinable parts in `build123d`. Unless explicitly instructed otherwise, assume the target process is **3-axis CNC milling** in **6061 Aluminum** or **Delrin (POM)** using standard cylindrical end mills.

---

## 1. Internal Vertical Corners (CRITICAL)

CNC end mills are cylindrical rotating tools. **It is physically impossible to mill a sharp $90^\circ$ internal vertical corner.**

* **Mandatory Internal Vertical Fillets:** Every internal vertical corner of a pocket, slot, or step *must* have a `fillet`.
* **Corner Radius Rule:** Choose an internal vertical corner radius $R$ that is slightly larger than a standard end mill radius (to prevent tool chatter and allow smooth toolpaths):
  * Minimum practical radius: **1.5 mm – 2.0 mm** (allows a 3 mm or 1/8" end mill).
  * Preferred radius: **3.2 mm – 4.0 mm** (allows a 6 mm or 1/4" end mill).
  * **Depth-to-Radius Ratio:** Keep the internal corner radius $R \ge \frac{1}{6} \times \text{pocket depth}$ (ideally $R \ge \frac{1}{3} \times \text{pocket depth}$).
* **Dogbone / T-Bone Reliefs:** If a square mating part must fit into a milled pocket, add circular **dogbone cutouts** at the corners rather than leaving sharp $90^\circ$ corners.

---

## 2. Tool Access, Setups, & Undercuts

Every machined feature must be directly reachable by a cutting tool approaching from the $+Z$ axis (or from orthogonal faces if multi-setup machining is acceptable).

* **Minimize Setups:** Design all features (pockets, holes, bosses) to be accessible from the **top face ($+Z$)** whenever possible. If features are needed on the opposite side ($-Z$), keep them simple to minimize flip-setup alignment costs.
* **No Internal Cavities:** Never design enclosed hollow voids or internal channels.
* **Avoid Undercuts:** Do not design overhanging ledges, T-slots, or internal grooves unless explicitly required (they require specialized lollipop or T-slot cutters and dramatically increase cost).

---

## 3. Pocket Depth & Wall Thickness

Long, thin end mills deflect and chatter, ruining surface finish and breaking tools.

* **Pocket Depth Limit:** Keep pocket depth $\le 3\times\text{ to }4\times$ the narrowest pocket width (or tool diameter).
* **Minimum Wall Thickness:**
  * **Metals (Aluminum/Steel):** Minimum **0.8 mm – 1.0 mm** (prefer $\ge 1.5\text{ mm}$ for structural stability).
  * **Plastics (Delrin/Acrylic/PEEK):** Minimum **1.5 mm – 2.0 mm** (thin plastic walls warp under clamping and cutting heat).
* **Minimum Floor Thickness:** Keep pocket floors at least **1.0 mm – 1.5 mm** thick in metal and **2.0 mm** in plastic.

---

## 4. Edge Treatments: Chamfers vs. Fillets

In CNC machining, edge geometry directly impacts machining time and cost.

* **Top & Outer Edges (Prefer Chamfers):** Use a $45^\circ$ **`chamfer`** (`0.5 mm – 1.5 mm`) on top and outer edges to break sharp burrs. Chamfers are cut in a single fast pass with a chamfer mill, whereas outer fillets require slow 3D ball-end-mill surfacing.
* **Pocket Floor Edges (Keep Sharp or Match Standard Radii):** Leave the bottom internal edges of pockets **sharp ($0\text{ mm}$ radius)**—flat end mills naturally produce sharp floor corners. Avoid arbitrary floor fillets unless required for stress relief.

---

## 5. Holes & Threaded Features

* **Standard Drill Sizes:** Design holes to match standard metric (e.g., `3.2 mm`, `4.2 mm`, `5.2 mm`, `6.2 mm`) or imperial drill diameters.
* **Hole Depth Limit:** Keep drilled hole depth $\le 4\times\text{diameter}$ (absolute max $10\times\text{diameter}$ for specialized deep-hole drilling).
* **Through-Holes vs. Blind Holes:** Prefer **through-holes** over blind holes whenever possible—they are easier to drill, tap, and clear chips from.
* **Tapped / Threaded Holes:**
  * Do **not** model 3D helical threads in CAD unless explicitly required for visualization; instead, model the hole at the **tap drill diameter** (e.g., `2.5 mm` for M3, `4.2 mm` for M5) and document the thread callout in code comments.
  * Keep thread depth between $1.5\times$ and $3\times$ the nominal diameter.
  * For **blind tapped holes**, add at least `2.0 mm – 3.0 mm` of extra unthreaded depth at the bottom for tap lead-in and chip clearance.
* **Edge Distance:** Keep the edge of any hole at least **1.5× hole diameter** (or $\ge 2.0\text{ mm}$) away from the outer edge of the part to prevent wall blowout.

---

## 6. Tolerances, Clearances, & Text

* **Standard CNC Tolerance:** Assume a general machining tolerance of **$\pm 0.10\text{ mm}$** (standard) or **$\pm 0.05\text{ mm}$** (precision).
* **Mating Clearances:**
  * **Press Fit:** `0.00 mm` to `-0.02 mm` (interference)
  * **Slip / Sliding Fit:** `+0.05 mm` to `+0.10 mm` radial clearance
  * **Clearance Fit:** `+0.15 mm` to `+0.25 mm` radial clearance
* **Engraved Text:**
  * Prefer **debossed (engraved)** text over embossed (raised) text—machining away the entire surrounding surface just to leave raised letters is extremely expensive.
  * Use sans-serif fonts with minimum stroke width $\ge 0.8\text{ mm}$ and depth `0.3 mm – 0.5 mm`.