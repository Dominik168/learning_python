"""Cviceni 00 -- spousti STEJNE testy jako ``tests/unit/test_00_datatypes.py``, ale proti ``cviceni.py``.

Testy se importuji z unit souboru (``import *``) a fixture ``m`` se tu prepise,
aby vracela modul ``cviceni``. Kdyz test selze, pytest ukaze zdrojak testu
v ``tests/unit/test_00_datatypes.py`` -- tam se podivej, co se ocekava.
"""

from types import ModuleType

import pytest

from tests._loader import load_module
from tests.unit.test_00_datatypes import *  # noqa: F401,F403


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("00_datatypes", "cviceni")
