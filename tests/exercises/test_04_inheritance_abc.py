"""Cviceni 04 -- stejne testy jako ``tests/unit/test_04_inheritance_abc.py``, ale proti ``cviceni.py``."""

from types import ModuleType

import pytest

from tests._loader import load_module
from tests.unit.test_04_inheritance_abc import *  # noqa: F401,F403


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("04_inheritance_abc", "cviceni")
