"""Testy lekce 00 -- datove typy.

Stejne testy se spousti i proti ``cviceni.py`` (viz ``tests/exercises/test_00_datatypes.py``).
Testy dostavaji testovany modul pres fixture ``m``.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from types import ModuleType

import pytest

from tests._loader import load_module


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_module("00_datatypes", "reseni")


# --- classify_value ---------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, "none"),
        (True, "bool"),
        (False, "bool"),
        (0, "int"),
        (42, "int"),
        (3.14, "float"),
        ("", "str"),
        ([1, 2], "list"),
        ({"a": 1}, "dict"),
        ((1, 2), "other"),
        ({1, 2}, "other"),
    ],
)
def test_classify_value(m: ModuleType, value: object, expected: str) -> None:
    assert m.classify_value(value) == expected


# --- to_spark_type_name -----------------------------------------------------


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, "void"),
        (True, "boolean"),
        (7, "bigint"),
        (1.5, "double"),
        ("abc", "string"),
        (Decimal("1.20"), "decimal"),
        (datetime(2026, 3, 29, 2, 30), "timestamp"),
        (date(2026, 3, 29), "date"),
    ],
)
def test_to_spark_type_name(m: ModuleType, value: object, expected: str) -> None:
    assert m.to_spark_type_name(value) == expected


def test_to_spark_type_name_unsupported_raises_type_error(m: ModuleType) -> None:
    with pytest.raises(TypeError):
        m.to_spark_type_name([1, 2, 3])


# --- safe_to_decimal --------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("12.5", Decimal("12.50")),
        (" 3,5 ", Decimal("3.50")),
        ("0.005", Decimal("0.01")),  # ROUND_HALF_UP
        ("-4", Decimal("-4.00")),
        ("", None),
        ("   ", None),
        (None, None),
        ("abc", None),
    ],
)
def test_safe_to_decimal(m: ModuleType, raw: str | None, expected: Decimal | None) -> None:
    assert m.safe_to_decimal(raw) == expected


def test_safe_to_decimal_returns_decimal_not_float(m: ModuleType) -> None:
    assert isinstance(m.safe_to_decimal("1.10"), Decimal)


# --- sum_money --------------------------------------------------------------


def test_sum_money_is_exact(m: ModuleType) -> None:
    # Ve floatu by 0.1 + 0.2 != 0.3
    assert m.sum_money(["0.1", "0.2"]) == Decimal("0.30")


def test_sum_money_skips_invalid_and_empty(m: ModuleType) -> None:
    assert m.sum_money(["10", "", "abc", None, "2,5"]) == Decimal("12.50")


def test_sum_money_empty_list(m: ModuleType) -> None:
    result = m.sum_money([])
    assert result == Decimal("0.00")
    assert str(result) == "0.00"


# --- append_item (mutable default trap) -------------------------------------


def test_append_item_without_bucket_creates_new_list_each_time(m: ModuleType) -> None:
    first = m.append_item("a")
    second = m.append_item("b")
    assert first == ["a"]
    assert second == ["b"]
    assert first is not second


def test_append_item_with_bucket_mutates_and_returns_it(m: ModuleType) -> None:
    bucket = ["x"]
    result = m.append_item("y", bucket)
    assert result is bucket
    assert bucket == ["x", "y"]


# --- dedupe_preserve_order --------------------------------------------------


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        (["b", "a", "b", "c", "a"], ["b", "a", "c"]),
        ([], []),
        (["x"], ["x"]),
    ],
)
def test_dedupe_preserve_order(m: ModuleType, items: list[str], expected: list[str]) -> None:
    assert m.dedupe_preserve_order(items) == expected


# --- count_by_key -----------------------------------------------------------


def test_count_by_key(m: ModuleType) -> None:
    rows = [
        {"store": "PRG", "amount": 1},
        {"store": "BRN", "amount": 2},
        {"store": "PRG", "amount": 3},
        {"amount": 4},
        {"store": None},
    ]
    assert m.count_by_key(rows, "store") == {"PRG": 2, "BRN": 1, "<missing>": 2}


def test_count_by_key_converts_values_to_str(m: ModuleType) -> None:
    assert m.count_by_key([{"k": 1}, {"k": 1}, {"k": 2}], "k") == {"1": 2, "2": 1}


# --- merge_configs ----------------------------------------------------------


def test_merge_configs_override_wins_and_merges_nested(m: ModuleType) -> None:
    base = {"spark": {"a": 1, "b": 2}, "name": "job"}
    override = {"spark": {"b": 3, "c": 4}, "debug": True}
    assert m.merge_configs(base, override) == {
        "spark": {"a": 1, "b": 3, "c": 4},
        "name": "job",
        "debug": True,
    }


def test_merge_configs_does_not_mutate_inputs(m: ModuleType) -> None:
    base = {"spark": {"a": 1}, "other": {"x": 1}}
    override = {"spark": {"a": 2}}
    result = m.merge_configs(base, override)
    result["other"]["x"] = 999  # zapis do vysledku nesmi prosaknout do base
    assert base == {"spark": {"a": 1}, "other": {"x": 1}}
    assert override == {"spark": {"a": 2}}


def test_merge_configs_non_dict_override_replaces_dict(m: ModuleType) -> None:
    assert m.merge_configs({"a": {"b": 1}}, {"a": 5}) == {"a": 5}
