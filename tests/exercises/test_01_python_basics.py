"""Cviceni 01 -- stejne testy jako ``tests/unit/test_01_python_basics.py``, ale proti ``cviceni.py``."""

from types import ModuleType

import pytest

from tests._loader import load_module
from tests.unit.test_01_python_basics import *  # noqa: F401,F403


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("01_python_basics", "cviceni")
