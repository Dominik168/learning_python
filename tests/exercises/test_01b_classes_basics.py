"""Cviceni 01b -- stejne testy jako ``tests/unit/test_01b_classes_basics.py``, ale proti ``cviceni.py``."""

from types import ModuleType

import pytest

from tests._loader import load_module
from tests.unit.test_01b_classes_basics import *  # noqa: F401,F403


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("01b_classes_basics", "cviceni")
