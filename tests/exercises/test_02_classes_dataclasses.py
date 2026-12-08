"""Cviceni 02 -- stejne testy jako ``tests/unit/test_02_classes_dataclasses.py``, ale proti ``cviceni.py``."""

from types import ModuleType

import pytest

from tests._loader import load_module
from tests.unit.test_02_classes_dataclasses import *  # noqa: F401,F403


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("02_classes_dataclasses", "cviceni")
