"""Lekce 07 -- referencni testy ke ``kod.py`` (reseni cviceni na psani testu).

Bezi i proti "mutantum" (kopie kodu s chybou): promenna prostredi ``KOD_VARIANT``.
Kontrolu, ze tyto testy vsechny mutanty chytaji, dela ``test_07_mutants_are_catchable.py``.
"""

from __future__ import annotations

import os
from decimal import Decimal
from pathlib import Path
from types import ModuleType

import pytest

from tests._mutants import VARIANT_ENV, load_variant


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load_variant(os.getenv(VARIANT_ENV, "kod"))


@pytest.fixture
def cart(m: ModuleType):
    return m.Cart()


# --- apply_discount ---------------------------------------------------------


def test_apply_discount_takes_percent_off(m: ModuleType) -> None:
    assert m.apply_discount(Decimal("100.00"), 25) == Decimal("75.00")


@pytest.mark.parametrize(
    ("price", "percent", "expected"),
    [
        ("100.00", 0, "100.00"),
        ("100.00", 100, "0.00"),
        ("19.99", 10, "17.99"),
        ("10.05", 50, "5.03"),  # 5.025 -> pulka nahoru
    ],
)
def test_apply_discount_edge_cases_and_rounding(m: ModuleType, price: str, percent: int, expected: str) -> None:
    assert m.apply_discount(Decimal(price), percent) == Decimal(expected)


@pytest.mark.parametrize("percent", [-1, 101])
def test_apply_discount_rejects_percent_out_of_range(m: ModuleType, percent: int) -> None:
    with pytest.raises(ValueError, match="percent"):
        m.apply_discount(Decimal("10.00"), percent)


# --- normalize_sku ----------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("abc", "ABC"), ("  abc  ", "ABC"), ("a b", "A-B"), ("a_b", "A-B")],
)
def test_normalize_sku_cleans_input(m: ModuleType, raw: str, expected: str) -> None:
    assert m.normalize_sku(raw) == expected


@pytest.mark.parametrize("raw", ["", "   "])
def test_normalize_sku_rejects_empty(m: ModuleType, raw: str) -> None:
    with pytest.raises(ValueError):
        m.normalize_sku(raw)


# --- Cart -------------------------------------------------------------------


def test_cart_merges_same_sku_and_totals(cart) -> None:
    cart.add("a", Decimal("2.50"), qty=2)
    cart.add("A ", Decimal("2.50"))

    assert cart.items == {"A": 3}
    assert cart.total() == Decimal("7.50")


def test_cart_total_of_empty_cart_is_zero(cart) -> None:
    assert cart.total() == Decimal("0.00")


@pytest.mark.parametrize("qty", [0, -1])
def test_cart_rejects_non_positive_qty(cart, qty: int) -> None:
    with pytest.raises(ValueError, match="qty"):
        cart.add("a", Decimal("1.00"), qty=qty)


def test_cart_items_returns_a_copy(cart) -> None:
    cart.add("a", Decimal("1.00"))

    cart.items["A"] = 99

    assert cart.items == {"A": 1}


# --- read_prices ------------------------------------------------------------


def test_read_prices_skips_invalid_rows(m: ModuleType, tmp_path: Path) -> None:
    csv_file = tmp_path / "prices.csv"
    csv_file.write_text('sku,price\na_1,"1,50"\nb,2.00\n,3.00\nc,abc\n', encoding="utf-8")

    assert m.read_prices(csv_file) == {"A-1": Decimal("1.50"), "B": Decimal("2.00")}
