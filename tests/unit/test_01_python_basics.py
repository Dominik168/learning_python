"""Testy lekce 01 -- Python basics, jednoduse.

Stejne testy se spousti i proti ``cviceni.py`` (``tests/exercises/test_01_python_basics.py``).
"""

from __future__ import annotations

from types import ModuleType

import pytest

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("01_python_basics", "reseni")


# --- greet ------------------------------------------------------------------


def test_greet_uses_default_greeting(m: ModuleType) -> None:
    assert m.greet("Eva") == "Ahoj, Eva!"


def test_greet_with_custom_greeting(m: ModuleType) -> None:
    assert m.greet("Eva", "Dobry den") == "Dobry den, Eva!"


def test_greet_accepts_keyword_argument(m: ModuleType) -> None:
    assert m.greet(greeting="Cau", name="Jan") == "Cau, Jan!"


# --- average ----------------------------------------------------------------


@pytest.mark.parametrize(("numbers", "expected"), [([1, 2, 3], 2.0), ([10], 10.0), ([1, 2], 1.5)])
def test_average_of_numbers(m: ModuleType, numbers: list[float], expected: float) -> None:
    assert m.average(numbers) == expected


def test_average_of_empty_list_is_zero(m: ModuleType) -> None:
    assert m.average([]) == 0.0


# --- even_numbers -----------------------------------------------------------


def test_even_numbers_keeps_only_even_in_order(m: ModuleType) -> None:
    assert m.even_numbers([5, 2, 3, 4, 8]) == [2, 4, 8]


def test_even_numbers_without_even_returns_empty_list(m: ModuleType) -> None:
    assert m.even_numbers([1, 3]) == []


def test_even_numbers_does_not_change_input(m: ModuleType) -> None:
    data = [1, 2, 3]

    m.even_numbers(data)

    assert data == [1, 2, 3]


# --- word_lengths -----------------------------------------------------------


def test_word_lengths_maps_word_to_length(m: ModuleType) -> None:
    assert m.word_lengths(["kava", "caj"]) == {"kava": 4, "caj": 3}


def test_word_lengths_of_empty_list_is_empty_dict(m: ModuleType) -> None:
    assert m.word_lengths([]) == {}


# --- count_letter -----------------------------------------------------------


@pytest.mark.parametrize(("text", "letter", "expected"), [("Banan", "a", 2), ("Banan", "A", 2), ("abc", "x", 0)])
def test_count_letter_ignores_case(m: ModuleType, text: str, letter: str, expected: int) -> None:
    assert m.count_letter(text, letter) == expected


# --- safe_divide ------------------------------------------------------------


def test_safe_divide_divides(m: ModuleType) -> None:
    assert m.safe_divide(10, 4) == 2.5


def test_safe_divide_by_zero_returns_none(m: ModuleType) -> None:
    assert m.safe_divide(1, 0) is None


# --- join_names -------------------------------------------------------------


def test_join_names_with_default_separator(m: ModuleType) -> None:
    assert m.join_names("Eva", "Jan", "Petr") == "Eva, Jan, Petr"


def test_join_names_with_custom_separator(m: ModuleType) -> None:
    assert m.join_names("Eva", "Jan", separator=" a ") == "Eva a Jan"


def test_join_names_without_names_is_empty_string(m: ModuleType) -> None:
    assert m.join_names() == ""


# --- format_options ---------------------------------------------------------


def test_format_options_sorts_by_key(m: ModuleType) -> None:
    assert m.format_options(sep=";", header=True) == "header=True, sep=;"


def test_format_options_without_options_is_empty_string(m: ModuleType) -> None:
    assert m.format_options() == ""


# --- apply_twice ------------------------------------------------------------


def test_apply_twice_calls_function_two_times(m: ModuleType) -> None:
    assert m.apply_twice(lambda x: x + 1, 5) == 7


def test_apply_twice_works_with_text(m: ModuleType) -> None:
    assert m.apply_twice(str.upper, "ab") == "AB"


# --- shout (obalovac / dekorator) -------------------------------------------


def test_shout_makes_result_uppercase(m: ModuleType) -> None:
    @m.shout
    def greet(name: str) -> str:
        return f"ahoj {name}"

    assert greet("eva") == "AHOJ EVA"


def test_shout_passes_keyword_arguments(m: ModuleType) -> None:
    @m.shout
    def greet(name: str, greeting: str = "ahoj") -> str:
        return f"{greeting} {name}"

    assert greet(greeting="cau", name="jan") == "CAU JAN"


def test_shout_can_wrap_a_function_without_decorator_syntax(m: ModuleType) -> None:
    loud = m.shout(lambda: "tise")

    assert loud() == "TISE"


# --- count_calls (obalovac / dekorator) -------------------------------------


def test_count_calls_starts_at_zero(m: ModuleType) -> None:
    @m.count_calls
    def add(a: int, b: int) -> int:
        return a + b

    assert add.calls == 0


def test_count_calls_counts_each_call_and_keeps_result(m: ModuleType) -> None:
    @m.count_calls
    def add(a: int, b: int) -> int:
        return a + b

    assert add(1, 2) == 3
    assert add(3, b=4) == 7
    assert add.calls == 2


def test_count_calls_keeps_separate_counters_per_function(m: ModuleType) -> None:
    @m.count_calls
    def first() -> None:
        return None

    @m.count_calls
    def second() -> None:
        return None

    first()
    first()
    second()

    assert (first.calls, second.calls) == (2, 1)
