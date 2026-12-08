"""Nacitani modulu z adresaru lekci.

Adresare lekci zacinaji cislem (``src/00_datatypes``), takze je nejde importovat
klasickym ``import src.00_datatypes.reseni`` -- identifikator v Pythonu nesmi zacinat
cislici. Proto modul nacteme "rucne" pres :mod:`importlib`.
"""

from __future__ import annotations

import importlib.util
import sys
from functools import cache
from pathlib import Path
from types import ModuleType

SRC_DIR = Path(__file__).resolve().parents[1] / "src"


@cache
def load_module(lesson: str, name: str) -> ModuleType:
    """Nacte ``src/<lesson>/<name>.py`` jako modul.

    Parameters
    ----------
    lesson : str
        Nazev adresare lekce, napr. ``"00_datatypes"``.
    name : str
        ``"reseni"`` nebo ``"cviceni"``.

    Returns
    -------
    ModuleType
        Nacteny modul (cachovany -- kazdy soubor se spusti jen jednou).
    """
    path = SRC_DIR / lesson / f"{name}.py"
    if not path.exists():
        raise FileNotFoundError(path)
    module_name = f"lesson_{lesson}_{name}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # @dataclass si dohledava modul v sys.modules -- bez registrace by spadl.
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module
