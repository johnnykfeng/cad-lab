# Resin 3D Printing (SLA/MSLA/DLP) Design Guidelines for AI-Generated CAD

This document provides Design for Additive Manufacturing (DfAM) rules for generating resin-printable parts in `build123d`. Unless explicitly instructed otherwise, assume the target manufacturing process is **MSLA / SLA vat photopolymerization** with a **0.05 mm layer height** and standard or ABS-like photopolymer resin.

---

## 1. Material Behavior & Structural Design

Unlike FDM parts, resin prints are nearly **isotropic** (uniform strength in X, Y, and Z), but standard photopolymer resins are **brittle** and prone to warping during post-curing.

* **Generous Internal Fillets:** Sharp internal corners act as severe stress concentrators in brittle resins. Always apply a `fillet` of at least **0.5 mm – 1.5 mm** to internal corners.
* **Avoid Thin Snap-Fits:** Standard resin will snap rather than flex. Only design snap-fit cantilevers if explicitly targeting "Tough" or "Engineering" resin, and keep deflection strains low.
* **Warping Prevention:** Large, thin flat plates tend to warp during UV post-curing. Add structural ribs (at least **1.5 mm** thick) or increase plate thickness to $\ge 2.5\text{ mm}$ for large flat surfaces.

---

## 2. Hollowing, Suction Cups, & Drain Holes

Resin prints are pulled out of a liquid vat layer by layer. Trapped air or liquid creates massive suction forces ("cupping") that cause print failures, layer shifts, or blowouts.

* **Avoid Enclosed Cavities:** Never leave a completely sealed hollow volume inside a part. Uncured liquid resin trapped inside will eventually cause the part to crack and leak.
* **Wall Thickness for Hollow Parts:** If shelling a part (`offset(amount=-wall_thickness)`), use a minimum wall thickness of **2.0 mm – 2.5 mm** for structural integrity.
* **Drain / Vent Holes:** Every hollow cavity or cup-shaped geometry *must* include at least **two drain holes** (minimum **3.0 mm – 4.0 mm** diameter):
  * One near the lowest point (closest to the build plate) to relieve vacuum suction during printing.
  * One near the opposite end to allow uncured resin to drain and IPA/wash solvent to flush through.

---

## 3. Wall Thickness & Minimum Feature Sizes

Resin printers achieve much higher resolution than FDM, allowing finer details, but unsupported thin features will deform under peel forces.

* **Minimum Wall Thickness:**
  * Supported walls (connected on 2+ sides): **0.8 mm – 1.0 mm**
  * Unsupported walls / flanges: **1.2 mm – 1.5 mm**
  * Structural / load-bearing walls: **2.0 mm – 3.0 mm**
* **Minimum Pins & Posts:** Avoid pins smaller than **1.0 mm** in diameter; keep height-to-diameter ratios $\le 4:1$ unless supported.
* **Embossed / Debossed Text & Details:**
  * Minimum stroke width: **0.3 mm – 0.4 mm**
  * Minimum depth / height: **0.2 mm – 0.4 mm**
  * Debossed (recessed) text prints crisper than embossed text and is less likely to chip during post-processing.

---

## 4. Tolerances & Clearances

Resin printing is significantly more accurate than FDM, though light bleed (over-exposure) and post-cure shrinkage (~1–2%) still affect mating parts.

| Fit Type | Clearance (per side / radial) | Total Gap (diametral / width) | Use Case |
| :--- | :--- | :--- | :--- |
| **Tight / Press Fit** | `0.05 mm` | `0.10 mm` | Bearings, magnets, alignment pins |
| **Snug / Sliding Fit** | `0.10 mm – 0.15 mm` | `0.20 mm – 0.30 mm` | Enclosures, lids, sliding parts |
| **Loose / Free Fit** | `0.20 mm – 0.25 mm` | `0.40 mm – 0.50 mm` | Hinges, moving assemblies, gears |

* **Parametric Clearance:** Expose a `clearance` parameter (default `0.15` mm for resin) in the configuration dataclass.
* **Avoid Print-in-Place Tight Clearances:** Liquid resin can get trapped in tight gaps ($< 0.3\text{ mm}$) and cure solid due to light bleed. Design assemblies as separate parts whenever possible.

---

## 5. Holes, Threads, & Fasteners

* **Small Holes (< 1.0 mm):** Avoid very small deep holes; surface tension traps uncured resin inside them, causing them to clog shut.
* **Avoid Direct Tapping:** Do not design self-tapping screw holes in standard resin—the material will crack. Instead:
  * Use **captive nuts** (hex pockets with `+0.15 mm` clearance across flats).
  * Use **glued-in brass inserts** (standard resin does not melt like thermoplastics, so heat-set inserts do *not* work; use epoxy-bonded or press-fit knurled inserts).
  * Use **modeled coarse threads** (M6 or larger) only when necessary, with `0.15 mm` radial clearance.

---

## 6. Overhangs, Islands, & Orientation

Unlike FDM, resin parts are typically angled at $30^\circ\text{–}45^\circ$ in the slicer and printed on supports.

* **Export Flat:** Still orient the CAD model cleanly on $Z = 0$ in `build123d` for standard CAD conventions, unless the part is specifically designed to print flat on the build plate.
* **Avoid Unreachable Internal Islands:** Do not design internal overhangs or floating features inside narrow cavities where support structures cannot be physically reached and removed after printing.
* **Elephant's Foot (Flat-on-Plate Parts):** If a part is intended to be printed directly on the build plate without supports, add a **0.4 mm – 0.6 mm** $45^\circ$ chamfer around the bottom ($Z = 0$) perimeter to compensate for bottom-layer over-exposure.