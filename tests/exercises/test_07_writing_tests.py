"""Lekce 07 -- CVICENI: napis testy ke ``src/07_writing_tests/kod.py``.

Postup: precti ``theory/07_writing_tests.html`` a ``kod.py`` (docstringy rikaji, co ma kod delat).
Pak nahrad v kazdem testu radek ``pytest.fail(...)`` svym testem. Prvni test je hotovy jako vzor.

    pytest tests/exercises/test_07_writing_tests.py -v

Druhy soubor (``test_07_writing_tests_detect_bugs.py``) pusti tvoje testy proti verzim kodu
s umyslnou chybou a over, ze je chytis. Spust ho az kdyz jsou tvoje testy zelene:

    pytest tests/exercises/test_07_writing_tests_detect_bugs.py -v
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
    """VZOR: 25 % z 100.00 je 75.00. Vsimni si Decimal ze stringu a assert na stejny typ."""
    assert m.apply_discount(Decimal("100.00"), 25) == Decimal("75.00")


def test_apply_discount_edge_cases_and_rounding(m: ModuleType) -> None:
    """TODO: pres @pytest.mark.parametrize vyzkousej (cena, procento, ocekavano):
    hranice 0 % a 100 %, bezny pripad (19.99 a 10 %) a zaokrouhleni pulky NAHORU
    (10.05 a 50 % -> 5.025 -> 5.03). Hint: parametrize("price, percent, expected", [...]).
    """
    pytest.fail("TODO: napis parametrizovany test")


def test_apply_discount_rejects_percent_out_of_range(m: ModuleType) -> None:
    """TODO: -1 a 101 musi vyhodit ValueError. Hint: with pytest.raises(ValueError): ..."""
    pytest.fail("TODO: napis test na vyjimku")


# --- normalize_sku ----------------------------------------------------------


def test_normalize_sku_cleans_input(m: ModuleType) -> None:
    """TODO: parametrize -- velka pismena, orezani okraju, mezera -> pomlcka, podtrzitko -> pomlcka."""
    pytest.fail("TODO: napis parametrizovany test")


def test_normalize_sku_rejects_empty(m: ModuleType) -> None:
    """TODO: prazdny retezec i retezec jen z mezer -> ValueError."""
    pytest.fail("TODO: napis test na vyjimku")


# --- Cart -------------------------------------------------------------------


def test_cart_merges_same_sku_and_totals(cart) -> None:
    """TODO: pridej dvakrat stejne zbozi (jednou jako "a", podruhe jako "A " s mezerou),
    over ``cart.items`` a ``cart.total()``. Fixture ``cart`` ti dava novy prazdny kosik.
    """
    pytest.fail("TODO: napis test")


def test_cart_total_of_empty_cart_is_zero(cart) -> None:
    """TODO: prazdny kosik ma total Decimal("0.00")."""
    pytest.fail("TODO: napis test")


def test_cart_rejects_non_positive_qty(cart) -> None:
    """TODO: pocet 0 a -1 -> ValueError (parametrize + pytest.raises)."""
    pytest.fail("TODO: napis test")


def test_cart_items_returns_a_copy(cart) -> None:
    """TODO: zmen vraceny slovnik (``cart.items["A"] = 99``) a over, ze kosik zustal stejny.
    Souvisi s lekci 00 (mutabilita a kopie).
    """
    pytest.fail("TODO: napis test")


# --- read_prices ------------------------------------------------------------


def test_read_prices_skips_invalid_rows(m: ModuleType, tmp_path: Path) -> None:
    """TODO: zapis do ``tmp_path / "prices.csv"`` cenik (hlavicka ``sku,price``) se ctyrmi radky:
    platny s desetinnou carkou ("1,50" v uvozovkach), platny s teckou, radek s prazdnym SKU
    a radek s cenou "abc". Over, ze vysledek obsahuje jen dva platne radky.
    Hint: ``tmp_path`` je docasna slozka, kterou pytest sam uklidi.
    """
    pytest.fail("TODO: napis test")
