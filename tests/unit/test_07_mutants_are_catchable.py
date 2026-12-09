"""Overeni, ze referencni testy lekce 07 odhali kazdeho mutanta (a ze prochazi nad spravnym kodem)."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests._mutants import MUTANTS, run_suite

REFERENCE_TESTS = Path(__file__).with_name("test_07_writing_tests.py")


def test_reference_tests_pass_on_correct_code() -> None:
    result = run_suite(REFERENCE_TESTS, "kod")

    assert result.returncode == 0, result.stdout


@pytest.mark.parametrize("mutant", sorted(MUTANTS))
def test_reference_tests_catch_mutant(mutant: str) -> None:
    result = run_suite(REFERENCE_TESTS, mutant)

    assert result.returncode != 0, f"mutant {mutant} proklouzl -- test ho nechyta"
