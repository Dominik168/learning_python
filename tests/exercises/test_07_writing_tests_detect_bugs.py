"""Lekce 07 -- spusti TVOJE testy proti kodu s umyslnou chybou (mutanty) a over, ze je chytis.

Dobry test selze, kdyz se kod pokazi. Nejdriv musi tvoje testy projit nad spravnym kodem,
pak musi nad kazdym mutantem aspon jeden test selhat.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests._mutants import MUTANTS, run_suite

STUDENT_TESTS = Path(__file__).with_name("test_07_writing_tests.py")


@pytest.fixture(scope="module")
def baseline_ok() -> bool:
    return run_suite(STUDENT_TESTS, "kod").returncode == 0


@pytest.mark.parametrize("mutant", sorted(MUTANTS))
def test_my_tests_catch_mutant(mutant: str, baseline_ok: bool) -> None:
    if not baseline_ok:
        pytest.fail(
            "Nejdriv musi tvoje testy projit nad spravnym kodem: pytest tests/exercises/test_07_writing_tests.py"
        )

    result = run_suite(STUDENT_TESTS, mutant)

    assert result.returncode != 0, f"Mutant '{mutant}' proklouzl -- tvoje testy ho nechytily. Co jsi netestoval?"
