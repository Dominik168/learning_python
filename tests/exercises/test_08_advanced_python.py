"""Cviceni 08 -- stejne testy jako ``tests/unit/test_08_advanced_python.py``, ale proti ``cviceni.py``."""

from types import ModuleType

import pytest

from tests._loader import load_module
from tests.unit.test_08_advanced_python import *  # noqa: F401,F403


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("08_advanced_python", "cviceni")
