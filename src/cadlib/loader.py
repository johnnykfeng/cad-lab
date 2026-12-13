"""Dynamic import of per-model ``model.py`` files."""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def load_model_module(model_dir: str | Path) -> ModuleType:
    """Import ``model.py`` from a model directory under a unique module name.

    Every model uses the same ``model.py`` filename, so each one is registered in
    ``sys.modules`` under a name derived from its path to avoid collisions.

    Args:
        model_dir: Directory containing ``model.py``.

    Returns:
        The imported module (exposing ``Params`` and ``build``).

    Raises:
        FileNotFoundError: If ``model.py`` is missing.
        ImportError: If the module cannot be loaded.
    """
    model_path = (Path(model_dir) / "model.py").resolve()
    if not model_path.is_file():
        raise FileNotFoundError(f"Missing model.py in {model_path.parent}")
    digest = hashlib.sha1(str(model_path).encode("utf-8")).hexdigest()[:10]
    module_name = f"cad_model_{digest}"
    spec = importlib.util.spec_from_file_location(module_name, model_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot import {model_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module  # required for @dataclass resolution
    spec.loader.exec_module(module)
    return module
