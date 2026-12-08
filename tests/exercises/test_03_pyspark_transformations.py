"""Cviceni 03 -- stejne testy jako ``tests/unit/test_03_pyspark_transformations.py``, ale proti ``cviceni.py``."""

from types import ModuleType

import pytest

from tests._loader import load_module
from tests.unit.test_03_pyspark_transformations import *  # noqa: F401,F403


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("03_pyspark_transformations", "cviceni")
