# calibration_bracket

Category: `examples` | Process: `fdm` | Material: PETG

![Overview](previews/overview.png)

## Description

Reference L-bracket (40 x 30 x 30 mm) demonstrating the repo conventions: a parametric `Params`
dataclass, M3 clearance holes from `cadlib.hardware`, a 45 degree bottom chamfer (no bottom
fillets), an internal fillet at the wall/base junction, and vertical corner fillets. Dress-up
features are applied last.

## Parameters

See the `Params` dataclass in `model.py` (all dimensions in millimeters).

## Build

```bash
uv run cad verify models/examples/calibration_bracket
```
